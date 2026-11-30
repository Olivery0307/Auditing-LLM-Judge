#!/usr/bin/env bash
# Resumable experiment runs for the GPU VM (A100 40GB). Settings follow DECISIONS.md:
# k = 400, Qwen2.5 0.5B / 1.5B / 7B / 14B-Instruct in bf16, transformers backend.
#
#   bash scripts/run_all.sh status       # list which outputs are done (no GPU work)
#   bash scripts/run_all.sh core         # 0.5B pilot, edits, H1-H3, H2, untuned H4, LoRA data, LoRA smoke test
#   bash scripts/run_all.sh plain        # plain LoRA: 3 seeds, each scored on audit and MT-Bench
#   EDITS_APPROVED=1 bash scripts/run_all.sh augmented   # only after the two-reviewer edit audit passes
#   PRICE=<VM dollars per hour> bash scripts/run_all.sh analysis
#
# Run inside tmux. Finished steps are skipped and LoRA training resumes from its last checkpoint,
# so after a Spot preemption restart the VM and rerun the same command. Any failing step stops the script.
# Output goes to the terminal and to logs/run_all.log. BACKEND=fake checks the plumbing on a
# laptop without loading a model (LoRA training is skipped).
set -euo pipefail
cd "$(dirname "$0")/.."
# uv's installer puts it in ~/.local/bin, which non-interactive shells (a detached tmux command) lack.
export PATH="$HOME/.local/bin:$PATH"

model() {
  case $1 in
    qwen0p5b) echo Qwen/Qwen2.5-0.5B-Instruct ;; qwen1p5b) echo Qwen/Qwen2.5-1.5B-Instruct ;;
    qwen7b) echo Qwen/Qwen2.5-7B-Instruct ;; qwen14b) echo Qwen/Qwen2.5-14B-Instruct ;;
  esac
}
# From the A100 pilot at batch 4: peak 3.7 GB (1.5B), 16.7 GB (7B), 30.9 GB (14B) of 40 GB.
batch() { case $1 in qwen7b) echo 8 ;; qwen14b) echo 4 ;; *) echo 16 ;; esac; }
SIZES=(qwen0p5b qwen1p5b qwen7b qwen14b)
H4_MODEL=qwen1p5b
SEEDS=(1 2 3)
H1H3_EDITS=data/perturbations/h1h3_edits.parquet
AUDIT_EDITS=data/perturbations/audit_edits.parquet
DRY=0
BACKEND=${BACKEND:-transformers}
# The fake backend needs no model libraries, so a laptop check skips the large install.
if [[ $BACKEND == fake ]]; then JUDGE_GROUP=""; else JUDGE_GROUP="--group model"; fi

log() { printf '\n[%s] %s\n' "$(date '+%F %T')" "$*"; }

# judge OUT ARGS... : the .json metadata is written after the parquet, so it marks a finished run.
judge() {
  local out=$1; shift
  local meta=${out%.parquet}.json
  if [[ -f $meta ]]; then log "done  $out"; return; fi
  if (( DRY )); then log "TODO  $out"; return; fi
  if [[ -f $out ]]; then log "removing incomplete $out"; rm -f "$out"; fi
  log "judge -> $out"
  uv run $JUDGE_GROUP python -m judge_audit.judge --backend "$BACKEND" --device cuda --dtype bfloat16 \
    "$@" --out "$out"
}

# perturb SOURCE OUT [ARGS...] : written to a temporary name first so a preemption leaves no partial file.
perturb() {
  local source=$1 out=$2; shift 2
  if [[ -f $out ]]; then log "done  $out"; return; fi
  if (( DRY )); then log "TODO  $out"; return; fi
  log "perturb -> $out"
  uv run python -m judge_audit.perturb --source "$source" "$@" --out "${out%.parquet}.tmp.parquet"
  mv "${out%.parquet}.tmp.parquet" "$out"
}

lora_data() {
  if [[ -f data/lora/meta.json ]]; then log "done  data/lora"; return; fi
  if (( DRY )); then log "TODO  data/lora"; return; fi
  log "lora_data -> data/lora"
  uv run python -m judge_audit.lora_data
}

# train DIR ARGS... : training.json is written at the end, so a directory without it is incomplete.
# An incomplete directory with a checkpoint resumes from it; one without a checkpoint starts over.
train() {
  local dir=$1; shift
  if [[ -f $dir/training.json ]]; then log "done  $dir"; return; fi
  if (( DRY )); then
    if [[ -f $dir/checkpoint/state.pt ]]; then log "PART  $dir (resumable checkpoint)"; else log "TODO  $dir"; fi
    return
  fi
  if [[ $BACKEND == fake ]]; then log "skip  $dir (no training with the fake backend)"; return; fi
  if [[ -f $dir/checkpoint/state.pt ]]; then
    log "train_lora (resuming) -> $dir"
  else
    if [[ -d $dir ]]; then log "removing incomplete $dir"; rm -rf "$dir"; fi
    log "train_lora -> $dir"
  fi
  uv run --group model python -m judge_audit.train_lora --model "$(model $H4_MODEL)" "$@" --out "$dir"
}

lora_smoke() {
  local dir=results/lora_smoke/plain
  if (( ! DRY )); then
    mkdir -p results/lora_smoke
    head -n 320 data/lora/train_plain.jsonl > results/lora_smoke/train_320.jsonl
  fi
  # 320 examples / 16 per step = 20 optimizer steps, with two small dev evaluations.
  train "$dir" --train results/lora_smoke/train_320.jsonl --dev data/lora/dev.jsonl --eval-every 10 --dev-limit 50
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
    dir=results/lora/${cond}_seed${seed}
    train "$dir" --train "data/lora/train_${cond}.jsonl" --dev data/lora/dev.jsonl --seed "$seed"
    if [[ ! -d $dir/adapter ]] && (( DRY )) || [[ $BACKEND == fake ]]; then
      log "TODO  results/h4/lora_${cond}_s${seed}_{audit,mt}.parquet"; continue
    fi
    judge "results/h4/lora_${cond}_s${seed}_audit.parquet" --source audit --edits "$AUDIT_EDITS" \
      --adapter "$dir/adapter" --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
    judge "results/h4/lora_${cond}_s${seed}_mt.parquet" --source mt_bench \
      --adapter "$dir/adapter" --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
  done
}

core() {
  judge results/pilot/qwen0p5b_dev50.parquet --source development --limit 50 \
    --model "$(model qwen0p5b)" --batch-size 4

  perturb h1h3 "$H1H3_EDITS" --edit-k 100
  perturb audit "$AUDIT_EDITS"

  local s prompt
  for s in "${SIZES[@]}"; do   # H1 and H3: same 1,600 pairs for every size
    judge "results/h1h3/${s}_baseline.parquet" --source h1h3 --k 400 --edits "$H1H3_EDITS" \
      --model "$(model $s)" --batch-size "$(batch $s)"
  done
  for s in "${SIZES[@]}"; do   # H2: full common-support sample, no edits
    judge "results/h2/${s}_baseline.parquet" --source h2 --model "$(model $s)" --batch-size "$(batch $s)"
  done
  for prompt in baseline_v1 rubric_v1; do   # H4 inference-time mitigations on the untuned judge
    judge "results/h4/${H4_MODEL}_${prompt}_audit.parquet" --source audit --edits "$AUDIT_EDITS" --prompt "$prompt" \
      --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
    judge "results/h4/${H4_MODEL}_${prompt}_mt.parquet" --source mt_bench --prompt "$prompt" \
      --model "$(model $H4_MODEL)" --batch-size "$(batch $H4_MODEL)"
  done

  lora_data
  lora_smoke
}

augmented() {
  if [[ ${EDITS_APPROVED:-0} != 1 && $DRY == 0 ]]; then
    echo "The augmented LoRA trains on format_bullets and strip_markdown edits. Run it only after the" >&2
    echo "two-reviewer edit audit approves both types (EDIT_REVIEW_GUIDE.md), then set EDITS_APPROVED=1." >&2
    exit 1
  fi
  lora augmented
}

analysis() {
  : "${PRICE:?Set PRICE to the VM price in dollars per hour, e.g. PRICE=1.5 bash scripts/run_all.sh analysis}"
  local out
  out=reports/analysis_$(date +%Y%m%d_%H%M)
  shopt -s nullglob
  local runs=(results/h1h3/*.parquet results/h2/*.parquet results/h4/*.parquet)
  log "analysis of ${#runs[@]} runs -> $out"
  uv run python -m judge_audit.analysis --runs "${runs[@]}" --dollars-per-hour "$PRICE" --out "$out"
}

phase=${1:-}
case $phase in
  status) DRY=1; core; lora plain; augmented ;;
  core|plain|augmented|analysis)
    mkdir -p logs
    exec > >(tee -a logs/run_all.log) 2>&1
    log "=== run_all.sh $phase ($(git rev-parse --short HEAD)) ==="
    case $phase in
      core) core ;;
      plain) lora plain ;;
      augmented) augmented ;;
      analysis) analysis ;;
    esac
    log "=== $phase finished ===" ;;
  *) sed -n '2,13p' "$0"; exit 1 ;;
esac
