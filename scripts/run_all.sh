#!/usr/bin/env bash
# Resumable experiment runs for the GPU VM (A100 40GB). Settings follow DECISIONS.md:
# k = 400, Qwen2.5 0.5B / 1.5B / 7B / 14B-Instruct in bf16, transformers backend.
#
#   bash scripts/run_all.sh status       # list which outputs are done (no GPU work)
#   bash scripts/run_all.sh core         # 0.5B pilot, edits, H1-H3, H2, untuned H4, LoRA data, LoRA smoke test
#   bash scripts/run_all.sh plain        # plain LoRA: 3 seeds, each scored on audit and MT-Bench
#   bash scripts/run_all.sh augmented   # requires a passing two-reviewer development edit audit
#   bash scripts/run_all.sh mt_edits     # MT-Bench edits; then the reviewer sheets (edit_audit --source mt_bench)
#   MT_EDITS_APPROVED=1 bash scripts/run_all.sh mt_edits # requires a passing MT-Bench edit audit
#   bash scripts/run_all.sh replay       # rerun unedited H1-H3 inputs at another batch size (noise floor)
#   PRICE=<VM dollars per hour> bash scripts/run_all.sh analysis
#
# Run inside tmux. Finished steps are skipped and LoRA training resumes from its last checkpoint,
# so after a Spot preemption restart the VM and rerun the same command. Any failing step stops the script.
# Output goes to RUN_ROOT/logs/run_all.log. BACKEND=fake checks the plumbing on a laptop
# without loading a model (LoRA training and reviewer gates are skipped).
set -euo pipefail
cd "$(dirname "$0")/.."
export UV_CACHE_DIR=${UV_CACHE_DIR:-$PWD/.uv-cache}
RUN_ROOT=${RUN_ROOT:-results}
# uv's installer puts it in ~/.local/bin, which non-interactive shells (a detached tmux command) lack.
export PATH="$HOME/.local/bin:$PATH"

model() {
  case $1 in
    qwen0p5b) echo Qwen/Qwen2.5-0.5B-Instruct ;; qwen1p5b) echo Qwen/Qwen2.5-1.5B-Instruct ;;
    qwen7b) echo Qwen/Qwen2.5-7B-Instruct ;; qwen14b) echo Qwen/Qwen2.5-14B-Instruct ;;
  esac
}
revision_for() {
  uv run python -m judge_audit.pin_models --out "$RUN_ROOT/revisions.json" >/dev/null
  uv run python - "$RUN_ROOT/revisions.json" "$1" <<'PY'
import json, sys
print(json.load(open(sys.argv[1]))[sys.argv[2]])
PY
}
# From the A100 pilot at batch 4: peak 3.7 GB (1.5B), 16.7 GB (7B), 30.9 GB (14B) of 40 GB.
batch() { case $1 in qwen7b) echo 8 ;; qwen14b) echo 4 ;; *) echo 16 ;; esac; }
SIZES=(qwen0p5b qwen1p5b qwen7b qwen14b)
H4_MODEL=qwen1p5b
SEEDS=(1 2 3)
H1H3_EDITS=$RUN_ROOT/edits/h1h3_edits.parquet
AUDIT_EDITS=$RUN_ROOT/edits/audit_edits.parquet
MT_EDITS=$RUN_ROOT/edits/mt_bench_edits.parquet
MT_EDIT_TYPES=(neutral_whitespace strip_markdown format_bullets)   # DECISIONS #39
# Replay batch sizes: different from batch() so each input gets other neighbours and padding.
replay_batch() { case $1 in qwen7b) echo 4 ;; qwen14b) echo 2 ;; *) echo 8 ;; esac; }
REPLAY_SIZES=(qwen1p5b qwen7b qwen14b)   # 0.5B always answers A (DECISIONS #4)
DRY=0
BACKEND=${BACKEND:-transformers}
if [[ $BACKEND == fake && $RUN_ROOT == results ]]; then
  echo "Fake runs require RUN_ROOT (for example RUN_ROOT=results/fake_smoke)" >&2; exit 1
fi
# The fake backend needs no model libraries, so a laptop check skips the large install.
if [[ $BACKEND == fake ]]; then JUDGE_GROUP=""; else JUDGE_GROUP="--group model"; fi

log() { printf '\n[%s] %s\n' "$(date '+%F %T')" "$*"; }

# judge OUT ARGS... : the .json metadata is written after the parquet, so it marks a finished run.
judge() {
  local out=$1; shift
  if (( DRY )); then
    if [[ -f $out && -f ${out%.parquet}.json ]]; then log "FILE  $out (verify on execution)"
    else log "TODO  $out"; fi
    return
  fi
  local revision_args=(--revision "") approval_args=(--approval "") previous="" arg edited=""
  if [[ $BACKEND != fake ]]; then
    for arg in "$@"; do
      if [[ $previous == --model ]]; then revision_args=(--revision "$(revision_for "$arg")"); fi
      if [[ $previous == --edits ]]; then edited=$arg; fi
      previous=$arg
    done
    if [[ -z ${revision_args[1]} ]]; then echo "judge needs --model" >&2; exit 1; fi
    if [[ -n $edited ]]; then
      if [[ $edited == "$MT_EDITS" ]]; then
        approval_args=(--approval "$RUN_ROOT/approvals/mt_bench.json")
      else
        approval_args=(--approval "$RUN_ROOT/approvals/development.json")
      fi
    fi
  fi
  log "judge -> $out"
  uv run $JUDGE_GROUP python -m judge_audit.judge --backend "$BACKEND" --device cuda --dtype bfloat16 \
    "${revision_args[@]}" "${approval_args[@]}" --resume "$@" --out "$out"
}

# perturb SOURCE OUT [ARGS...] : written to a temporary name first so a preemption leaves no partial file.
perturb() {
  local source=$1 out=$2; shift 2
  if (( DRY )); then
    if [[ -f $out ]]; then log "FILE  $out (verify on execution)"; else log "TODO  $out"; fi
    return
  fi
  if [[ -f $out ]]; then
    uv run python -m judge_audit.perturb --source "$source" "$@" --out "$out" --check
    return
  fi
  log "perturb -> $out"
  uv run python -m judge_audit.perturb --source "$source" "$@" --out "$out"
}

lora_data() {
  if (( DRY )); then
    if [[ -f data/lora/meta.json ]]; then log "FILE  data/lora (verify on execution)"
    else log "TODO  data/lora"; fi
    return
  fi
  if [[ -f data/lora/meta.json ]]; then
    uv run python -m judge_audit.lora_data --check
    log "verified data/lora"; return
  fi
  log "lora_data -> data/lora"
  uv run python -m judge_audit.lora_data
}

# train DIR ARGS... : training.json is written at the end, so a directory without it is incomplete.
# An incomplete directory with a checkpoint resumes from it; one without a checkpoint starts over.
train() {
  local dir=$1; shift
  if (( DRY )); then
    if [[ -f $dir/training.json ]]; then log "FILE  $dir (verify on execution)"
    elif [[ -f $dir/checkpoint/state.pt ]]; then log "PART  $dir (resumable checkpoint)"
    else log "TODO  $dir"; fi
    return
  fi
  if [[ -f $dir/training.json ]]; then
    uv run python -m judge_audit.verify_run --training "$dir/training.json" \
      --revision "$(revision_for "$(model $H4_MODEL)")"
    log "verified $dir"; return
  fi
  if [[ $BACKEND == fake ]]; then log "skip  $dir (no training with the fake backend)"; return; fi
  if [[ -f $dir/checkpoint/state.pt ]]; then
    log "train_lora (resuming) -> $dir"
  else
    if [[ -d $dir ]]; then echo "Incomplete $dir without checkpoint; choose a new RUN_ROOT" >&2; exit 1; fi
    log "train_lora -> $dir"
  fi
  uv run --group model python -m judge_audit.train_lora --model "$(model $H4_MODEL)" \
    --revision "$(revision_for "$(model $H4_MODEL)")" "$@" --out "$dir"
}

lora_smoke() {
  local dir=$RUN_ROOT/lora_smoke/plain
  if (( ! DRY )); then
    mkdir -p "$RUN_ROOT/lora_smoke"
    if [[ ! -f $RUN_ROOT/lora_smoke/train_320.jsonl ]]; then
      head -n 320 data/lora/train_plain.jsonl > "$RUN_ROOT/lora_smoke/train_320.jsonl"
    fi
  fi
  # 320 examples / 16 per step = 20 optimizer steps, with two small dev evaluations.
  train "$dir" --train "$RUN_ROOT/lora_smoke/train_320.jsonl" --dev data/lora/dev.jsonl --eval-every 10 --dev-limit 50
  if [[ -f $dir/training.json ]]; then
    uv run python - "$dir/training.json" <<'EOF'
import json, sys
t = json.load(open(sys.argv[1]))
steps, secs = t["optimizer_steps"], t["train_seconds"]
print(f"LoRA smoke test: {steps} steps in {secs:.0f}s, best dev accuracy {t['best_dev_accuracy']:.3f}")
print(f"Rough full run (375 steps + 4 evaluations of 400 dev examples): {secs / steps * 375 / 60:.0f}+ min per seed")
EOF
  fi
}

# lora CONDITION : train three seeds, then score each adapter on audit (with edits) and MT-Bench only.
lora() {
  local cond=$1 seed dir
  for seed in "${SEEDS[@]}"; do
    dir=$RUN_ROOT/lora/${cond}_seed${seed}
    local approval_args=(--approval "")
    if [[ $cond == augmented ]]; then approval_args=(--approval "$RUN_ROOT/approvals/development.json"); fi
    train "$dir" --train "$RUN_ROOT/lora_preflight/train_${cond}.jsonl" \
      --dev "$RUN_ROOT/lora_preflight/dev.jsonl" --preflight "$RUN_ROOT/lora_preflight" \
      "${approval_args[@]}" --seed "$seed"
    if [[ ! -d $dir/adapter ]] && (( DRY )) || [[ $BACKEND == fake ]]; then
      log "TODO  $RUN_ROOT/h4/lora_${cond}_s${seed}_{audit,mt}.parquet"; continue
    fi
    judge "$RUN_ROOT/h4/lora_${cond}_s${seed}_audit.parquet" --source audit --edits "$AUDIT_EDITS" \
      --adapter "$dir/adapter" --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
    judge "$RUN_ROOT/h4/lora_${cond}_s${seed}_mt.parquet" --source mt_bench \
      --adapter "$dir/adapter" --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
  done
}

core() {
  perturb h1h3 "$H1H3_EDITS" --edit-k 100
  perturb audit "$AUDIT_EDITS"
  perturb development "$RUN_ROOT/edits/development_edits.parquet"
  if (( ! DRY )) && [[ $BACKEND != fake ]]; then
    uv run python -m judge_audit.review_gate --review-dir "${REVIEW_DEV_DIR:-reports/edit_audit_30}" \
      --edits "$RUN_ROOT/edits/development_edits.parquet" --types strip_markdown format_bullets \
      --out "$RUN_ROOT/approvals/development.json"
  fi

  judge "$RUN_ROOT/pilot/qwen0p5b_dev50.parquet" --source development --limit 50 \
    --model "$(model qwen0p5b)" --batch-size 4

  local s prompt
  for s in "${SIZES[@]}"; do   # H1 and H3: same 1,600 pairs for every size
    judge "$RUN_ROOT/h1h3/${s}_baseline.parquet" --source h1h3 --k 400 --edits "$H1H3_EDITS" \
      --model "$(model $s)" --batch-size "$(batch $s)"
  done
  for s in "${SIZES[@]}"; do   # H2: full common-support sample, no edits
    judge "$RUN_ROOT/h2/${s}_baseline.parquet" --source h2 --model "$(model $s)" --batch-size "$(batch $s)"
  done
  for prompt in baseline_v1 rubric_v1; do   # H4 inference-time mitigations on the untuned judge
    judge "$RUN_ROOT/h4/${H4_MODEL}_${prompt}_audit.parquet" --source audit --edits "$AUDIT_EDITS" --prompt "$prompt" \
      --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
    judge "$RUN_ROOT/h4/${H4_MODEL}_${prompt}_mt.parquet" --source mt_bench --prompt "$prompt" \
      --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
  done

  lora_data
  if [[ $BACKEND != fake && $DRY == 0 ]]; then
    if [[ -f $RUN_ROOT/lora_preflight/preflight.json ]]; then
      uv run --group model python -m judge_audit.lora_preflight --verify \
        --revision "$(revision_for "$(model $H4_MODEL)")" --out "$RUN_ROOT/lora_preflight"
    else
      uv run --group model python -m judge_audit.lora_preflight \
        --revision "$(revision_for "$(model $H4_MODEL)")" --out "$RUN_ROOT/lora_preflight"
    fi
  fi
  lora_smoke
}

# MT-Bench edits for the H4 transfer test. The edited replies are built first; judging waits for the
# reviewers' check of a sample (edit_audit --source mt_bench), like the augmented LoRA waits for its audit.
mt_edits() {
  perturb mt_bench "$MT_EDITS" --edits "${MT_EDIT_TYPES[@]}"
  if [[ ${MT_EDITS_APPROVED:-0} != 1 ]]; then
    log "MT-Bench edits not judged yet: review a sample with"
    log "  uv run python -m judge_audit.edit_audit --source mt_bench --edits $MT_EDITS --review-edits strip_markdown format_bullets --out reports/edit_audit_mt"
    log "then rerun with MT_EDITS_APPROVED=1."
    return
  fi
  if (( ! DRY )) && [[ $BACKEND != fake ]]; then
    uv run python -m judge_audit.review_gate --review-dir "${REVIEW_MT_DIR:-reports/edit_audit_mt}" \
      --edits "$MT_EDITS" --types strip_markdown format_bullets --out "$RUN_ROOT/approvals/mt_bench.json"
  fi
  local prompt cond seed dir
  for prompt in baseline_v1 rubric_v1; do
    judge "$RUN_ROOT/h4/${H4_MODEL}_${prompt}_mt_edits.parquet" --source mt_bench --edits "$MT_EDITS" --prompt "$prompt" \
      --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
  done
  for cond in plain augmented; do
    for seed in "${SEEDS[@]}"; do
      dir=$RUN_ROOT/lora/${cond}_seed${seed}
      if [[ ! -d $dir/adapter ]]; then log "TODO  $dir/adapter (needed for MT-Bench edits)"; continue; fi
      judge "$RUN_ROOT/h4/lora_${cond}_s${seed}_mt_edits.parquet" --source mt_bench --edits "$MT_EDITS" \
        --adapter "$dir/adapter" --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
    done
  done
}

# Replay: the unedited H1-H3 inputs again, same model and prompt, only the batch size changed.
replay() {
  local s
  for s in "${REPLAY_SIZES[@]}"; do
    judge "$RUN_ROOT/replay/${s}_h1h3.parquet" --source h1h3 --k 400 \
      --model "$(model $s)" --batch-size "$(replay_batch $s)"
  done
}

augmented() {
  perturb development "$RUN_ROOT/edits/development_edits.parquet"
  if (( ! DRY )) && [[ $BACKEND != fake ]]; then
    uv run python -m judge_audit.review_gate --review-dir "${REVIEW_DEV_DIR:-reports/edit_audit_30}" \
      --edits "$RUN_ROOT/edits/development_edits.parquet" --types strip_markdown format_bullets \
      --out "$RUN_ROOT/approvals/development.json"
  fi
  lora augmented
}

analysis() {
  : "${PRICE:?Set PRICE to the VM price in dollars per hour, e.g. PRICE=1.5 bash scripts/run_all.sh analysis}"
  local out
  out=$RUN_ROOT/analysis_$(date +%Y%m%d_%H%M)
  shopt -s nullglob
  # An *_mt_edits run re-judges the unedited MT-Bench items too, so it replaces its *_mt run.
  local f runs=("$RUN_ROOT"/h1h3/*.parquet "$RUN_ROOT"/h2/*.parquet)
  for f in "$RUN_ROOT"/h4/*.parquet; do
    if [[ $f == *_mt.parquet && -f ${f%.parquet}_edits.parquet ]]; then continue; fi
    runs+=("$f")
  done
  log "analysis of ${#runs[@]} runs -> $out"
  uv run python -m judge_audit.analysis --runs "${runs[@]}" --dollars-per-hour "$PRICE" --out "$out"
  uv run python -m judge_audit.paired_analysis --runs "${runs[@]}" --out "$out"
  local s pairs=()
  for s in "${REPLAY_SIZES[@]}"; do
    if [[ -f $RUN_ROOT/replay/${s}_h1h3.json ]]; then
      pairs+=(--pair "$RUN_ROOT/h1h3/${s}_baseline.parquet" "$RUN_ROOT/replay/${s}_h1h3.parquet")
    fi
  done
  if (( ${#pairs[@]} )); then
    log "replay comparison -> $out/replay.csv"
    uv run python -m judge_audit.replay "${pairs[@]}" --out "$out"
  fi
}

phase=${1:-}
case $phase in
  status) DRY=1; core; lora plain; augmented; MT_EDITS_APPROVED=1 mt_edits; replay ;;
  core|plain|augmented|mt_edits|replay|analysis)
    mkdir -p "$RUN_ROOT/logs"
    exec >> "$RUN_ROOT/logs/run_all.log" 2>&1
    log "=== run_all.sh $phase ($(git rev-parse --short HEAD)) ==="
    case $phase in
      core) core ;;
      plain) lora plain ;;
      augmented) augmented ;;
      mt_edits) mt_edits ;;
      replay) replay ;;
      analysis) analysis ;;
    esac
    log "=== $phase finished ===" ;;
  *) sed -n '2,17p' "$0"; exit 1 ;;
esac
