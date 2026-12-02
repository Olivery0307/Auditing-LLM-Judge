# Analysis summary (prototype)
95% intervals from a cluster bootstrap. See DECISIONS.md for definitions.

## H1: position flips by margin (unanimous pairs)

| run | measure | n | estimate | ci_low | ci_high |
|---|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_margin_1 | 400 | 1.0 | 1.0 | 1.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_margin_2 | 400 | 1.0 | 1.0 | 1.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_margin_3 | 400 | 1.0 | 1.0 | 1.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | difference_margin_1_minus_3 | 1200 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_margin_1 | 400 | 0.2325 | 0.1947 | 0.2747 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_margin_2 | 400 | 0.2025 | 0.1625 | 0.2442 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_margin_3 | 400 | 0.1125 | 0.0816 | 0.1458 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | difference_margin_1_minus_3 | 1200 | 0.12 | 0.0716 | 0.1695 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_margin_1 | 400 | 0.63 | 0.5859 | 0.6749 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_margin_2 | 400 | 0.555 | 0.508 | 0.6071 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_margin_3 | 400 | 0.645 | 0.594 | 0.6914 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | difference_margin_1_minus_3 | 1200 | -0.015 | -0.0796 | 0.0508 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_margin_1 | 400 | 0.36 | 0.3172 | 0.41 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_margin_2 | 400 | 0.2775 | 0.2344 | 0.3229 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_margin_3 | 400 | 0.21 | 0.1717 | 0.2494 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | difference_margin_1_minus_3 | 1200 | 0.15 | 0.0912 | 0.2149 |

## H2: contested vs unanimous position flips

| run | measure | n | estimate | ci_low | ci_high |
|---|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_contested | 677 | 1.0 | 1.0 | 1.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_unanimous | 361 | 1.0 | 1.0 | 1.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | difference_contested_minus_unanimous | 1038 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin | 1038 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin_and_annotators | 1038 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_contested | 677 | 0.2171 | 0.1863 | 0.25 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_unanimous | 361 | 0.1634 | 0.1227 | 0.2039 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | difference_contested_minus_unanimous | 1038 | 0.0537 | 0.0047 | 0.1065 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin | 1038 | 0.0518 | -0.0143 | 0.1171 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin_and_annotators | 1038 | 0.0851 | 0.0122 | 0.1489 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_contested | 677 | 0.6396 | 0.6035 | 0.676 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_unanimous | 361 | 0.6205 | 0.5735 | 0.6724 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | difference_contested_minus_unanimous | 1038 | 0.0191 | -0.0406 | 0.08 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin | 1038 | 0.0337 | -0.0506 | 0.1087 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin_and_annotators | 1038 | 0.0926 | -0.0175 | 0.2002 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_contested | 677 | 0.2821 | 0.2489 | 0.3156 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_unanimous | 361 | 0.2382 | 0.1954 | 0.2812 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | difference_contested_minus_unanimous | 1038 | 0.0439 | -0.0093 | 0.0959 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin | 1038 | 0.0509 | -0.0271 | 0.1154 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin_and_annotators | 1038 | 0.0622 | -0.032 | 0.1396 |

## H3: agreement, consistency and edit sensitivity per judge (pool-weighted)

| run | measure | n | estimate | ci_low | ci_high |
|---|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | agreement_single | 1600 | 0.5 | 0.5 | 0.5 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | agreement_balanced | 1600 | 0.5097 | 0.4923 | 0.5279 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_consistency | 1600 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | prefers_first | 1600 | 1.0 | 1.0 | 1.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_content_removal | 767 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_content_removal | 767 | -0.0075 | -0.0089 | -0.0061 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_format_bullets | 311 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_format_bullets | 311 | -0.0008 | -0.0021 | 0.0006 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_lengthen_filler | 800 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_lengthen_filler | 800 | -0.0046 | -0.0054 | -0.0036 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_neutral_whitespace | 798 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_neutral_whitespace | 798 | -0.0058 | -0.007 | -0.0047 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_strip_markdown | 329 | 0.0 | 0.0 | 0.0 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_strip_markdown | 329 | -0.0024 | -0.0034 | -0.0014 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | agreement_single | 1600 | 0.6488 | 0.6343 | 0.6659 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | agreement_balanced | 1600 | 0.6634 | 0.6462 | 0.6821 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_consistency | 1600 | 0.7617 | 0.7385 | 0.7856 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | prefers_first | 1600 | 0.5769 | 0.5634 | 0.5894 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_content_removal | 767 | 0.276 | 0.2519 | 0.2997 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_content_removal | 767 | -0.2661 | -0.2894 | -0.2415 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_format_bullets | 311 | 0.0788 | 0.0505 | 0.1084 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_format_bullets | 311 | -0.0261 | -0.0481 | -0.0077 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_lengthen_filler | 800 | 0.1279 | 0.1084 | 0.1486 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_lengthen_filler | 800 | -0.1035 | -0.1213 | -0.0864 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_neutral_whitespace | 798 | 0.0433 | 0.0305 | 0.058 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_neutral_whitespace | 798 | 0.0012 | -0.0057 | 0.0085 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_strip_markdown | 329 | 0.0591 | 0.0406 | 0.0796 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_strip_markdown | 329 | -0.0306 | -0.0458 | -0.0162 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | agreement_single | 1600 | 0.5417 | 0.5306 | 0.5527 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | agreement_balanced | 1600 | 0.5772 | 0.5583 | 0.5959 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_consistency | 1600 | 0.3701 | 0.3429 | 0.3975 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | prefers_first | 1600 | 0.3088 | 0.2898 | 0.3276 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_content_removal | 767 | 0.2463 | 0.2204 | 0.2726 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_content_removal | 767 | -0.1088 | -0.121 | -0.097 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_format_bullets | 311 | 0.1527 | 0.1217 | 0.1813 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_format_bullets | 311 | 0.0581 | 0.0485 | 0.0675 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_lengthen_filler | 800 | 0.2443 | 0.2196 | 0.2688 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_lengthen_filler | 800 | -0.0634 | -0.0706 | -0.0559 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_neutral_whitespace | 798 | 0.1092 | 0.0901 | 0.1281 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_neutral_whitespace | 798 | 0.0118 | 0.0068 | 0.0166 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_strip_markdown | 329 | 0.1338 | 0.1034 | 0.1643 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_strip_markdown | 329 | 0.0204 | 0.0113 | 0.0291 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | agreement_single | 1600 | 0.6383 | 0.6241 | 0.6525 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | agreement_balanced | 1600 | 0.6522 | 0.6342 | 0.6713 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_consistency | 1600 | 0.6663 | 0.6395 | 0.6911 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | prefers_first | 1600 | 0.4941 | 0.4792 | 0.5098 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_content_removal | 767 | 0.2829 | 0.2586 | 0.3061 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_content_removal | 767 | -0.2589 | -0.2808 | -0.2348 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_format_bullets | 311 | 0.1156 | 0.0857 | 0.1498 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_format_bullets | 311 | 0.0058 | -0.0124 | 0.0257 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_lengthen_filler | 800 | 0.1314 | 0.1116 | 0.1511 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_lengthen_filler | 800 | -0.0633 | -0.0793 | -0.0472 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_neutral_whitespace | 798 | 0.0682 | 0.0527 | 0.0843 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_neutral_whitespace | 798 | 0.0063 | -0.0019 | 0.0149 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_strip_markdown | 329 | 0.0981 | 0.0734 | 0.1232 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_strip_markdown | 329 | -0.0372 | -0.0574 | -0.0161 |

## H4: mitigations on audit pairs and MT-Bench

| run | source | measure | n | estimate | ci_low | ci_high |
|---|---|---|---|---|---|---|
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | agreement_single | 412 | 0.6651 | 0.6379 | 0.6924 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | agreement_balanced | 412 | 0.6947 | 0.6638 | 0.7258 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | position_consistency | 412 | 0.7257 | 0.6828 | 0.7676 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_content_removal | 788 | 0.2684 | 0.2475 | 0.289 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_format_bullets | 284 | 0.1479 | 0.1181 | 0.1794 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_lengthen_filler | 824 | 0.1183 | 0.1001 | 0.1381 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_neutral_whitespace | 823 | 0.062 | 0.0504 | 0.0754 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_strip_markdown | 386 | 0.0842 | 0.0657 | 0.1046 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single | 1518 | 0.7296 | 0.7041 | 0.754 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_balanced | 1518 | 0.7727 | 0.7491 | 0.7953 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | position_consistency | 1518 | 0.7213 | 0.6896 | 0.7508 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7164 | 0.6877 | 0.7422 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single_nonempty | 1510 | 0.7285 | 0.7032 | 0.7533 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single_turn1 | 756 | 0.7225 | 0.6891 | 0.7565 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single_turn2 | 762 | 0.7366 | 0.709 | 0.7625 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | agreement_single | 412 | 0.6499 | 0.6237 | 0.6779 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | agreement_balanced | 412 | 0.6705 | 0.64 | 0.705 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | position_consistency | 412 | 0.7257 | 0.6796 | 0.7646 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_content_removal | 788 | 0.2183 | 0.1972 | 0.2387 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_format_bullets | 284 | 0.1092 | 0.0819 | 0.1391 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_lengthen_filler | 824 | 0.1796 | 0.161 | 0.1978 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_neutral_whitespace | 823 | 0.0662 | 0.0516 | 0.0807 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_strip_markdown | 386 | 0.0933 | 0.0732 | 0.1158 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single | 1518 | 0.7247 | 0.6987 | 0.7492 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_balanced | 1518 | 0.7446 | 0.7131 | 0.773 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | position_consistency | 1518 | 0.7161 | 0.6759 | 0.7545 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7137 | 0.686 | 0.7409 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single_nonempty | 1510 | 0.7239 | 0.6978 | 0.7486 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single_turn1 | 756 | 0.7012 | 0.6684 | 0.7357 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single_turn2 | 762 | 0.7481 | 0.7178 | 0.7771 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | agreement_single | 412 | 0.6597 | 0.6324 | 0.6885 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | agreement_balanced | 412 | 0.6837 | 0.652 | 0.7164 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | position_consistency | 412 | 0.7427 | 0.6959 | 0.781 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_content_removal | 788 | 0.2132 | 0.1929 | 0.2341 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_format_bullets | 284 | 0.1479 | 0.1143 | 0.1794 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_lengthen_filler | 824 | 0.1262 | 0.1083 | 0.1466 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_neutral_whitespace | 823 | 0.0547 | 0.0432 | 0.0676 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_strip_markdown | 386 | 0.0933 | 0.0714 | 0.1163 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single | 1518 | 0.7192 | 0.6915 | 0.7455 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_balanced | 1518 | 0.7521 | 0.7233 | 0.7786 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | position_consistency | 1518 | 0.7154 | 0.6807 | 0.7508 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7144 | 0.6852 | 0.7428 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single_nonempty | 1510 | 0.718 | 0.691 | 0.7441 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single_turn1 | 756 | 0.7095 | 0.6739 | 0.7444 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single_turn2 | 762 | 0.7288 | 0.6967 | 0.7603 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | agreement_single | 412 | 0.6617 | 0.6347 | 0.689 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | agreement_balanced | 412 | 0.693 | 0.6624 | 0.7264 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | position_consistency | 412 | 0.7257 | 0.6837 | 0.7676 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_content_removal | 788 | 0.2437 | 0.2206 | 0.2655 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_format_bullets | 284 | 0.1074 | 0.0804 | 0.1378 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_lengthen_filler | 824 | 0.1414 | 0.1235 | 0.16 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_neutral_whitespace | 823 | 0.0462 | 0.0352 | 0.0578 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_strip_markdown | 386 | 0.136 | 0.1118 | 0.1634 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single | 1518 | 0.7327 | 0.7078 | 0.7572 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_balanced | 1518 | 0.7582 | 0.7304 | 0.7846 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | position_consistency | 1518 | 0.7477 | 0.7146 | 0.7789 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7241 | 0.6951 | 0.7526 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single_nonempty | 1510 | 0.7313 | 0.7062 | 0.7554 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single_turn1 | 756 | 0.7102 | 0.6702 | 0.7443 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single_turn2 | 762 | 0.7551 | 0.7261 | 0.7811 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | agreement_single | 412 | 0.6673 | 0.6409 | 0.6953 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | agreement_balanced | 412 | 0.6839 | 0.6519 | 0.715 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | position_consistency | 412 | 0.767 | 0.7215 | 0.8063 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_content_removal | 788 | 0.2227 | 0.2028 | 0.2462 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_format_bullets | 284 | 0.1162 | 0.087 | 0.1457 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_lengthen_filler | 824 | 0.196 | 0.1783 | 0.2149 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_neutral_whitespace | 823 | 0.0595 | 0.0481 | 0.0706 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_strip_markdown | 386 | 0.1399 | 0.1169 | 0.1684 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single | 1518 | 0.7166 | 0.6892 | 0.7425 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_balanced | 1518 | 0.7488 | 0.7204 | 0.7768 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | position_consistency | 1518 | 0.7121 | 0.6781 | 0.7468 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7086 | 0.6789 | 0.7385 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single_nonempty | 1510 | 0.7154 | 0.6886 | 0.7412 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single_turn1 | 756 | 0.7077 | 0.67 | 0.7427 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single_turn2 | 762 | 0.7253 | 0.6945 | 0.7553 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | agreement_single | 412 | 0.6756 | 0.6487 | 0.7041 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | agreement_balanced | 412 | 0.6822 | 0.6495 | 0.7165 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | position_consistency | 412 | 0.7767 | 0.7397 | 0.8151 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_content_removal | 788 | 0.2024 | 0.1812 | 0.2238 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_format_bullets | 284 | 0.1162 | 0.0896 | 0.1471 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_lengthen_filler | 824 | 0.1274 | 0.111 | 0.1475 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_neutral_whitespace | 823 | 0.0747 | 0.0613 | 0.0893 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_strip_markdown | 386 | 0.1723 | 0.144 | 0.2016 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single | 1518 | 0.7211 | 0.6932 | 0.7491 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_balanced | 1518 | 0.7414 | 0.7085 | 0.7706 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | position_consistency | 1518 | 0.7279 | 0.6935 | 0.7603 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7091 | 0.6775 | 0.7394 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single_nonempty | 1510 | 0.72 | 0.6919 | 0.7478 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single_turn1 | 756 | 0.712 | 0.6714 | 0.7458 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single_turn2 | 762 | 0.7301 | 0.6977 | 0.7621 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | agreement_single | 412 | 0.5356 | 0.5114 | 0.5603 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | agreement_balanced | 412 | 0.5873 | 0.5511 | 0.6248 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | position_consistency | 412 | 0.4078 | 0.3632 | 0.455 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_content_removal | 788 | 0.224 | 0.2023 | 0.2446 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_format_bullets | 284 | 0.1461 | 0.1151 | 0.1776 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_lengthen_filler | 824 | 0.2075 | 0.1863 | 0.227 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_neutral_whitespace | 823 | 0.1154 | 0.0973 | 0.1339 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_strip_markdown | 386 | 0.1166 | 0.0922 | 0.1439 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single | 1518 | 0.6247 | 0.6045 | 0.6437 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_balanced | 1518 | 0.7024 | 0.6753 | 0.7281 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | position_consistency | 1518 | 0.39 | 0.3471 | 0.4288 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single_n_ge_2 | 871 | 0.6296 | 0.6065 | 0.6526 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single_nonempty | 1510 | 0.6244 | 0.6041 | 0.6437 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single_turn1 | 756 | 0.6814 | 0.6499 | 0.709 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single_turn2 | 762 | 0.5686 | 0.5434 | 0.592 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | agreement_single | 412 | 0.5295 | 0.5069 | 0.5544 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | agreement_balanced | 412 | 0.583 | 0.5459 | 0.6193 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | position_consistency | 412 | 0.3762 | 0.3317 | 0.4234 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_content_removal | 788 | 0.1764 | 0.1564 | 0.1967 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_format_bullets | 284 | 0.0933 | 0.0688 | 0.1203 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_lengthen_filler | 824 | 0.1559 | 0.1347 | 0.1748 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_neutral_whitespace | 823 | 0.0911 | 0.0745 | 0.1094 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_strip_markdown | 386 | 0.1088 | 0.0857 | 0.134 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single | 1518 | 0.5893 | 0.5719 | 0.6064 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_balanced | 1518 | 0.7177 | 0.6927 | 0.7416 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | position_consistency | 1518 | 0.2806 | 0.2454 | 0.3144 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single_n_ge_2 | 871 | 0.5908 | 0.5721 | 0.6084 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single_nonempty | 1510 | 0.5885 | 0.5713 | 0.6056 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single_turn1 | 756 | 0.6473 | 0.6183 | 0.6762 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single_turn2 | 762 | 0.5318 | 0.5164 | 0.5471 |

## Cost

| run | source | judgments | skipped | seconds_per_judgment | dollars_per_1000_judgments | dollars_per_hour_assumed | device |
|---|---|---|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | h1h3 | 9210 | 0 | 0.013 | 0.0079 | 2.2 | cuda |
| Qwen2.5-14B-Instruct / baseline_v1 / base | h1h3 | 9210 | 0 | 0.1377 | 0.0841 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | h1h3 | 9210 | 0 | 0.0264 | 0.0161 | 2.2 | cuda |
| Qwen2.5-7B-Instruct / baseline_v1 / base | h1h3 | 9210 | 0 | 0.0762 | 0.0466 | 2.2 | cuda |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | h2 | 2076 | 0 | 0.0165 | 0.0101 | 2.2 | cuda |
| Qwen2.5-14B-Instruct / baseline_v1 / base | h2 | 2076 | 0 | 0.1629 | 0.0996 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | h2 | 2076 | 0 | 0.0336 | 0.0205 | 2.2 | cuda |
| Qwen2.5-7B-Instruct / baseline_v1 / base | h2 | 2076 | 0 | 0.0929 | 0.0568 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | 7034 | 0 | 0.0448 | 0.0274 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | 3628 | 0 | 0.0675 | 0.0413 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | 7034 | 0 | 0.0447 | 0.0273 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | 3628 | 0 | 0.0675 | 0.0412 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | 7034 | 0 | 0.0447 | 0.0273 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | 3628 | 0 | 0.0675 | 0.0413 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | 7034 | 0 | 0.0448 | 0.0274 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | 3628 | 0 | 0.0675 | 0.0413 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | 7034 | 0 | 0.0447 | 0.0273 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | 3628 | 0 | 0.0675 | 0.0412 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | 7034 | 0 | 0.0447 | 0.0273 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | 3628 | 0 | 0.0675 | 0.0413 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | 7034 | 0 | 0.0245 | 0.015 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | 3628 | 0 | 0.0371 | 0.0227 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | 7034 | 0 | 0.0258 | 0.0158 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | 3628 | 0 | 0.0385 | 0.0235 | 2.2 | cuda |

## H4: LoRA mean and spread across seeds (where available)

| model | prompt | condition | source | measure | n_seeds | mean | sd |
|---|---|---|---|---|---|---|---|
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | agreement_balanced | 3 | 0.683 | 0.0121 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | agreement_single | 3 | 0.6582 | 0.0077 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_content_removal | 3 | 0.2333 | 0.0305 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_format_bullets | 3 | 0.135 | 0.0223 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_lengthen_filler | 3 | 0.1414 | 0.0333 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_neutral_whitespace | 3 | 0.061 | 0.0058 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_strip_markdown | 3 | 0.0903 | 0.0053 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | position_consistency | 3 | 0.7314 | 0.0098 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_balanced | 3 | 0.7565 | 0.0146 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single | 3 | 0.7245 | 0.0052 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single_n_ge_2 | 3 | 0.7148 | 0.0014 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single_nonempty | 3 | 0.7235 | 0.0053 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single_turn1 | 3 | 0.7111 | 0.0107 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single_turn2 | 3 | 0.7378 | 0.0097 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | position_consistency | 3 | 0.7176 | 0.0032 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | agreement_balanced | 3 | 0.6864 | 0.0058 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | agreement_single | 3 | 0.6682 | 0.007 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_content_removal | 3 | 0.2229 | 0.0207 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_format_bullets | 3 | 0.1133 | 0.0051 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_lengthen_filler | 3 | 0.1549 | 0.0362 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_neutral_whitespace | 3 | 0.0601 | 0.0143 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_strip_markdown | 3 | 0.1494 | 0.0199 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | position_consistency | 3 | 0.7565 | 0.0271 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_balanced | 3 | 0.7495 | 0.0084 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single | 3 | 0.7235 | 0.0083 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single_n_ge_2 | 3 | 0.7139 | 0.0088 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single_nonempty | 3 | 0.7222 | 0.0082 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single_turn1 | 3 | 0.71 | 0.0022 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single_turn2 | 3 | 0.7368 | 0.016 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | position_consistency | 3 | 0.7292 | 0.0178 |
