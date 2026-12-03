import json
import random

import pandas as pd

from judge_audit.near_duplicates import (
    jaccard,
    response_overlap,
    shingles,
    similar_pairs,
)


def test_shingles_ignore_case_and_punctuation():
    assert shingles("One two, THREE four five!") == shingles("one two three four five")
    assert shingles("short prompt") == frozenset(["short prompt"])
    assert shingles("   ") == frozenset()


def test_similar_pairs_matches_brute_force():
    rng = random.Random(0)
    vocab = [f"w{i}" for i in range(30)]
    base = [[rng.choice(vocab) for _ in range(rng.randint(3, 25))] for _ in range(40)]
    # Add lightly edited copies so some pairs land near the threshold.
    docs = base + [words[:-1] + ["edit"] for words in base[:20]]
    sets = [shingles(" ".join(words)) for words in docs]
    left, right = sets[:30], sets[30:]
    for threshold in (0.5, 0.8, 1.0):
        expected = {(i, j) for i, a in enumerate(left) for j, b in enumerate(right) if a and jaccard(a, b) >= threshold}
        assert {(i, j) for i, j, _ in similar_pairs(left, right, threshold)} == expected


def test_response_overlap_finds_reused_answers_without_text():
    answer = "the quick brown fox jumps over the lazy dog near the river bank today"
    conv = lambda reply: json.dumps([{"role": "user", "content": "q"}, {"role": "assistant", "content": reply}])
    mt = pd.DataFrame([{"question_id": 81, "model_1": "m1", "model_2": "m2",
                        "conversation_1": conv(answer), "conversation_2": conv("something else entirely")}])
    pairs = pd.DataFrame([
        {"pair_id": "p1", "response_1": "unrelated text about cooking pasta at home", "response_2": answer,
         "turns": json.dumps([{"role": "user", "content": "x"}])},
        {"pair_id": "p2", "response_1": "a", "response_2": "b",
         "turns": json.dumps([{"role": "user", "content": "x"}, {"role": "assistant", "content": answer},
                              {"role": "user", "content": "y"}])},
    ])
    manifest = pd.DataFrame({"pair_id": ["p1", "p2"], "partition": ["train", "audit"]})
    found = response_overlap(pairs, manifest, mt, threshold=0.8)
    assert set(zip(found.pair_id, found.helpsteer_text, found.partition)) == {
        ("p1", "response_2", "train"), ("p2", "context_turn1", "audit")}
    assert set(found.mt_bench_answer) == {"q81_m1_turn1"}
