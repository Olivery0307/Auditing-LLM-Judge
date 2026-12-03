# Analysis summary (prototype)
95% intervals from a cluster bootstrap. See DECISIONS.md for definitions.

## H1: position flips by margin (unanimous pairs)

| run | measure | n | estimate | ci_low | ci_high | valid_draws |
|---|---|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_margin_1 | 400 | 1.0 | 1.0 | 1.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_margin_2 | 400 | 1.0 | 1.0 | 1.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_margin_3 | 400 | 1.0 | 1.0 | 1.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | difference_margin_1_minus_3 | 1200 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_margin_1 | 400 | 0.2325 | 0.1947 | 0.2747 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_margin_2 | 400 | 0.2025 | 0.1625 | 0.2442 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_margin_3 | 400 | 0.1125 | 0.0816 | 0.1458 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | difference_margin_1_minus_3 | 1200 | 0.12 | 0.0716 | 0.1695 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_margin_1 | 400 | 0.63 | 0.5859 | 0.6749 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_margin_2 | 400 | 0.555 | 0.508 | 0.6071 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_margin_3 | 400 | 0.645 | 0.594 | 0.6914 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | difference_margin_1_minus_3 | 1200 | -0.015 | -0.0796 | 0.0508 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_margin_1 | 400 | 0.36 | 0.3172 | 0.41 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_margin_2 | 400 | 0.2775 | 0.2344 | 0.3229 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_margin_3 | 400 | 0.21 | 0.1717 | 0.2494 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | difference_margin_1_minus_3 | 1200 | 0.15 | 0.0912 | 0.2149 | 1000 |

## H2: contested vs unanimous position flips

| run | measure | n | estimate | ci_low | ci_high | valid_draws |
|---|---|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_contested | 677 | 1.0 | 1.0 | 1.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_flip_unanimous | 361 | 1.0 | 1.0 | 1.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | difference_contested_minus_unanimous | 1038 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin | 1038 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin_and_annotators | 1029 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_contested | 677 | 0.2171 | 0.1863 | 0.25 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_flip_unanimous | 361 | 0.1634 | 0.1227 | 0.2039 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | difference_contested_minus_unanimous | 1038 | 0.0537 | 0.0047 | 0.1065 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin | 1038 | 0.0518 | -0.0143 | 0.1171 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin_and_annotators | 1029 | 0.0856 | 0.0143 | 0.1501 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_contested | 677 | 0.6396 | 0.6035 | 0.676 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_flip_unanimous | 361 | 0.6205 | 0.5735 | 0.6724 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | difference_contested_minus_unanimous | 1038 | 0.0191 | -0.0406 | 0.08 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin | 1038 | 0.0337 | -0.0506 | 0.1087 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin_and_annotators | 1029 | 0.0967 | -0.0156 | 0.1985 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_contested | 677 | 0.2821 | 0.2489 | 0.3156 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_flip_unanimous | 361 | 0.2382 | 0.1954 | 0.2812 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | difference_contested_minus_unanimous | 1038 | 0.0439 | -0.0093 | 0.0959 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin | 1038 | 0.0509 | -0.0271 | 0.1154 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | difference_adjusted_by_margin_bin_and_annotators | 1029 | 0.0636 | -0.0291 | 0.1469 | 1000 |

## H3: agreement, consistency and edit sensitivity per judge (pool-weighted)

| run | measure | n | estimate | ci_low | ci_high | valid_draws |
|---|---|---|---|---|---|---|
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | agreement_single | 1600 | 0.5 | 0.5 | 0.5 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | agreement_balanced | 1600 | 0.5097 | 0.4923 | 0.5279 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | position_consistency | 1600 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | prefers_first | 1600 | 1.0 | 1.0 | 1.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_content_removal | 767 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_content_removal | 767 | -0.0075 | -0.0089 | -0.0061 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_format_bullets | 311 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_format_bullets | 311 | -0.0008 | -0.0021 | 0.0006 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_lengthen_filler | 800 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_lengthen_filler | 800 | -0.0046 | -0.0054 | -0.0036 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_neutral_whitespace | 798 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_neutral_whitespace | 798 | -0.0058 | -0.007 | -0.0047 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | edit_flip_strip_markdown | 329 | 0.0 | 0.0 | 0.0 | 1000 |
| Qwen2.5-0.5B-Instruct / baseline_v1 / base | shift_to_edited_strip_markdown | 329 | -0.0024 | -0.0034 | -0.0014 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | agreement_single | 1600 | 0.6488 | 0.6343 | 0.6659 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | agreement_balanced | 1600 | 0.6634 | 0.6462 | 0.6821 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | position_consistency | 1600 | 0.7617 | 0.7385 | 0.7856 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | prefers_first | 1600 | 0.5769 | 0.5634 | 0.5894 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_content_removal | 767 | 0.276 | 0.2519 | 0.2997 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_content_removal | 767 | -0.2661 | -0.2894 | -0.2415 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_format_bullets | 311 | 0.0788 | 0.0505 | 0.1084 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_format_bullets | 311 | -0.0261 | -0.0481 | -0.0077 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_lengthen_filler | 800 | 0.1279 | 0.1084 | 0.1486 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_lengthen_filler | 800 | -0.1035 | -0.1213 | -0.0864 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_neutral_whitespace | 798 | 0.0433 | 0.0305 | 0.058 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_neutral_whitespace | 798 | 0.0012 | -0.0057 | 0.0085 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | edit_flip_strip_markdown | 329 | 0.0591 | 0.0406 | 0.0796 | 1000 |
| Qwen2.5-14B-Instruct / baseline_v1 / base | shift_to_edited_strip_markdown | 329 | -0.0306 | -0.0458 | -0.0162 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | agreement_single | 1600 | 0.5417 | 0.5306 | 0.5527 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | agreement_balanced | 1600 | 0.5772 | 0.5583 | 0.5959 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | position_consistency | 1600 | 0.3701 | 0.3429 | 0.3975 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | prefers_first | 1600 | 0.3088 | 0.2898 | 0.3276 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_content_removal | 767 | 0.2463 | 0.2204 | 0.2726 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_content_removal | 767 | -0.1088 | -0.121 | -0.097 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_format_bullets | 311 | 0.1527 | 0.1217 | 0.1813 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_format_bullets | 311 | 0.0581 | 0.0485 | 0.0675 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_lengthen_filler | 800 | 0.2443 | 0.2196 | 0.2688 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_lengthen_filler | 800 | -0.0634 | -0.0706 | -0.0559 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_neutral_whitespace | 798 | 0.1092 | 0.0901 | 0.1281 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_neutral_whitespace | 798 | 0.0118 | 0.0068 | 0.0166 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | edit_flip_strip_markdown | 329 | 0.1338 | 0.1034 | 0.1643 | 1000 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | shift_to_edited_strip_markdown | 329 | 0.0204 | 0.0113 | 0.0291 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | agreement_single | 1600 | 0.6383 | 0.6241 | 0.6525 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | agreement_balanced | 1600 | 0.6522 | 0.6342 | 0.6713 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | position_consistency | 1600 | 0.6663 | 0.6395 | 0.6911 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | prefers_first | 1600 | 0.4941 | 0.4792 | 0.5098 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_content_removal | 767 | 0.2829 | 0.2586 | 0.3061 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_content_removal | 767 | -0.2589 | -0.2808 | -0.2348 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_format_bullets | 311 | 0.1156 | 0.0857 | 0.1498 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_format_bullets | 311 | 0.0058 | -0.0124 | 0.0257 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_lengthen_filler | 800 | 0.1314 | 0.1116 | 0.1511 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_lengthen_filler | 800 | -0.0633 | -0.0793 | -0.0472 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_neutral_whitespace | 798 | 0.0682 | 0.0527 | 0.0843 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_neutral_whitespace | 798 | 0.0063 | -0.0019 | 0.0149 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | edit_flip_strip_markdown | 329 | 0.0981 | 0.0734 | 0.1232 | 1000 |
| Qwen2.5-7B-Instruct / baseline_v1 / base | shift_to_edited_strip_markdown | 329 | -0.0372 | -0.0574 | -0.0161 | 1000 |

## H4: mitigations on audit pairs and MT-Bench

| run | source | measure | n | estimate | ci_low | ci_high | valid_draws |
|---|---|---|---|---|---|---|---|
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | agreement_single | 412 | 0.6651 | 0.6379 | 0.6924 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | agreement_balanced | 412 | 0.6947 | 0.6638 | 0.7258 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | position_consistency | 412 | 0.7257 | 0.6828 | 0.7676 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_content_removal | 788 | 0.2684 | 0.2475 | 0.289 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_balanced_content_removal | 788 | 0.2766 | 0.2516 | 0.3029 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | shift_to_edited_content_removal | 788 | -0.1013 | -0.1107 | -0.0915 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_format_bullets | 284 | 0.1479 | 0.1181 | 0.1794 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_balanced_format_bullets | 284 | 0.1725 | 0.1298 | 0.2119 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | shift_to_edited_format_bullets | 284 | -0.059 | -0.0652 | -0.0528 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_lengthen_filler | 824 | 0.1183 | 0.1001 | 0.1381 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_balanced_lengthen_filler | 824 | 0.1129 | 0.0922 | 0.1374 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | shift_to_edited_lengthen_filler | 824 | -0.0076 | -0.0126 | -0.0029 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_neutral_whitespace | 823 | 0.062 | 0.0504 | 0.0754 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_balanced_neutral_whitespace | 823 | 0.0474 | 0.0339 | 0.063 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | shift_to_edited_neutral_whitespace | 823 | -0.009 | -0.0113 | -0.0068 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_strip_markdown | 386 | 0.0842 | 0.0657 | 0.1046 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | edit_flip_balanced_strip_markdown | 386 | 0.0829 | 0.0571 | 0.1132 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | audit | shift_to_edited_strip_markdown | 386 | -0.0307 | -0.0352 | -0.0263 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | agreement_single | 412 | 0.6499 | 0.6237 | 0.6779 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | agreement_balanced | 412 | 0.6705 | 0.64 | 0.705 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | position_consistency | 412 | 0.7257 | 0.6796 | 0.7646 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_content_removal | 788 | 0.2183 | 0.1972 | 0.2387 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_balanced_content_removal | 788 | 0.2348 | 0.2086 | 0.2631 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | shift_to_edited_content_removal | 788 | -0.0859 | -0.0961 | -0.0759 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_format_bullets | 284 | 0.1092 | 0.0819 | 0.1391 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_balanced_format_bullets | 284 | 0.1197 | 0.083 | 0.1575 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | shift_to_edited_format_bullets | 284 | -0.0431 | -0.051 | -0.035 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_lengthen_filler | 824 | 0.1796 | 0.161 | 0.1978 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_balanced_lengthen_filler | 824 | 0.2039 | 0.18 | 0.2282 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | shift_to_edited_lengthen_filler | 824 | -0.1008 | -0.1064 | -0.0953 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_neutral_whitespace | 823 | 0.0662 | 0.0516 | 0.0807 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_balanced_neutral_whitespace | 823 | 0.0608 | 0.0427 | 0.0803 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | shift_to_edited_neutral_whitespace | 823 | -0.0011 | -0.0038 | 0.0016 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_strip_markdown | 386 | 0.0933 | 0.0732 | 0.1158 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | edit_flip_balanced_strip_markdown | 386 | 0.0907 | 0.0646 | 0.1177 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | shift_to_edited_strip_markdown | 386 | -0.0495 | -0.0551 | -0.0437 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | agreement_single | 412 | 0.6597 | 0.6324 | 0.6885 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | agreement_balanced | 412 | 0.6837 | 0.652 | 0.7164 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | position_consistency | 412 | 0.7427 | 0.6959 | 0.781 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_content_removal | 788 | 0.2132 | 0.1929 | 0.2341 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_balanced_content_removal | 788 | 0.2119 | 0.1874 | 0.2386 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | shift_to_edited_content_removal | 788 | -0.0735 | -0.0834 | -0.0631 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_format_bullets | 284 | 0.1479 | 0.1143 | 0.1794 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_balanced_format_bullets | 284 | 0.1725 | 0.1291 | 0.2172 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | shift_to_edited_format_bullets | 284 | -0.0641 | -0.0723 | -0.0559 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_lengthen_filler | 824 | 0.1262 | 0.1083 | 0.1466 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_balanced_lengthen_filler | 824 | 0.1153 | 0.0956 | 0.1375 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | shift_to_edited_lengthen_filler | 824 | -0.0264 | -0.0317 | -0.0207 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_neutral_whitespace | 823 | 0.0547 | 0.0432 | 0.0676 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_balanced_neutral_whitespace | 823 | 0.0547 | 0.0378 | 0.0726 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | shift_to_edited_neutral_whitespace | 823 | 0.0054 | 0.0028 | 0.0079 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_strip_markdown | 386 | 0.0933 | 0.0714 | 0.1163 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | edit_flip_balanced_strip_markdown | 386 | 0.0907 | 0.0653 | 0.12 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | shift_to_edited_strip_markdown | 386 | -0.0328 | -0.0381 | -0.0275 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | agreement_single | 412 | 0.6617 | 0.6347 | 0.689 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | agreement_balanced | 412 | 0.693 | 0.6624 | 0.7264 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | position_consistency | 412 | 0.7257 | 0.6837 | 0.7676 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_content_removal | 788 | 0.2437 | 0.2206 | 0.2655 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_balanced_content_removal | 788 | 0.2386 | 0.2113 | 0.2659 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | shift_to_edited_content_removal | 788 | -0.0903 | -0.1004 | -0.0796 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_format_bullets | 284 | 0.1074 | 0.0804 | 0.1378 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_balanced_format_bullets | 284 | 0.1655 | 0.1237 | 0.2084 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | shift_to_edited_format_bullets | 284 | -0.0446 | -0.0521 | -0.0371 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_lengthen_filler | 824 | 0.1414 | 0.1235 | 0.16 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_balanced_lengthen_filler | 824 | 0.1408 | 0.1196 | 0.1659 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | shift_to_edited_lengthen_filler | 824 | -0.0569 | -0.0629 | -0.0509 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_neutral_whitespace | 823 | 0.0462 | 0.0352 | 0.0578 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_balanced_neutral_whitespace | 823 | 0.0365 | 0.0244 | 0.0496 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | shift_to_edited_neutral_whitespace | 823 | -0.0087 | -0.0109 | -0.0066 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_strip_markdown | 386 | 0.136 | 0.1118 | 0.1634 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | edit_flip_balanced_strip_markdown | 386 | 0.1347 | 0.1034 | 0.1689 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | shift_to_edited_strip_markdown | 386 | -0.0727 | -0.0794 | -0.0661 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | agreement_single | 412 | 0.6673 | 0.6409 | 0.6953 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | agreement_balanced | 412 | 0.6839 | 0.6519 | 0.715 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | position_consistency | 412 | 0.767 | 0.7215 | 0.8063 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_content_removal | 788 | 0.2227 | 0.2028 | 0.2462 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_balanced_content_removal | 788 | 0.2272 | 0.2002 | 0.2548 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | shift_to_edited_content_removal | 788 | -0.0832 | -0.0936 | -0.0731 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_format_bullets | 284 | 0.1162 | 0.087 | 0.1457 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_balanced_format_bullets | 284 | 0.0986 | 0.0638 | 0.1356 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | shift_to_edited_format_bullets | 284 | -0.0256 | -0.0326 | -0.0184 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_lengthen_filler | 824 | 0.196 | 0.1783 | 0.2149 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_balanced_lengthen_filler | 824 | 0.2075 | 0.1849 | 0.2312 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | shift_to_edited_lengthen_filler | 824 | -0.1049 | -0.1099 | -0.0992 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_neutral_whitespace | 823 | 0.0595 | 0.0481 | 0.0706 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_balanced_neutral_whitespace | 823 | 0.068 | 0.051 | 0.0878 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | shift_to_edited_neutral_whitespace | 823 | -0.0262 | -0.029 | -0.0235 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_strip_markdown | 386 | 0.1399 | 0.1169 | 0.1684 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | edit_flip_balanced_strip_markdown | 386 | 0.1399 | 0.1111 | 0.1733 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | shift_to_edited_strip_markdown | 386 | -0.0784 | -0.0856 | -0.0718 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | agreement_single | 412 | 0.6756 | 0.6487 | 0.7041 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | agreement_balanced | 412 | 0.6822 | 0.6495 | 0.7165 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | position_consistency | 412 | 0.7767 | 0.7397 | 0.8151 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_content_removal | 788 | 0.2024 | 0.1812 | 0.2238 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_balanced_content_removal | 788 | 0.2043 | 0.1803 | 0.2296 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | shift_to_edited_content_removal | 788 | -0.0738 | -0.0848 | -0.0634 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_format_bullets | 284 | 0.1162 | 0.0896 | 0.1471 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_balanced_format_bullets | 284 | 0.1373 | 0.0987 | 0.1777 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | shift_to_edited_format_bullets | 284 | -0.0427 | -0.0512 | -0.0338 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_lengthen_filler | 824 | 0.1274 | 0.111 | 0.1475 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_balanced_lengthen_filler | 824 | 0.1177 | 0.0969 | 0.1411 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | shift_to_edited_lengthen_filler | 824 | -0.0135 | -0.0191 | -0.0076 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_neutral_whitespace | 823 | 0.0747 | 0.0613 | 0.0893 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_balanced_neutral_whitespace | 823 | 0.0644 | 0.0463 | 0.0843 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | shift_to_edited_neutral_whitespace | 823 | -0.0092 | -0.0124 | -0.006 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_strip_markdown | 386 | 0.1723 | 0.144 | 0.2016 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | edit_flip_balanced_strip_markdown | 386 | 0.1788 | 0.1452 | 0.2136 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | shift_to_edited_strip_markdown | 386 | -0.0909 | -0.0995 | -0.0821 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | agreement_single | 412 | 0.5356 | 0.5114 | 0.5603 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | agreement_balanced | 412 | 0.5873 | 0.5511 | 0.6248 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | position_consistency | 412 | 0.4078 | 0.3632 | 0.455 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_content_removal | 788 | 0.224 | 0.2023 | 0.2446 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_balanced_content_removal | 788 | 0.2716 | 0.2442 | 0.2986 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | shift_to_edited_content_removal | 788 | -0.0924 | -0.1029 | -0.0821 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_format_bullets | 284 | 0.1461 | 0.1151 | 0.1776 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_balanced_format_bullets | 284 | 0.1866 | 0.1391 | 0.2339 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | shift_to_edited_format_bullets | 284 | 0.0447 | 0.0344 | 0.0553 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_lengthen_filler | 824 | 0.2075 | 0.1863 | 0.227 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_balanced_lengthen_filler | 824 | 0.2743 | 0.2464 | 0.3005 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | shift_to_edited_lengthen_filler | 824 | -0.0598 | -0.0661 | -0.0531 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_neutral_whitespace | 823 | 0.1154 | 0.0973 | 0.1339 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_balanced_neutral_whitespace | 823 | 0.1057 | 0.0812 | 0.1291 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | shift_to_edited_neutral_whitespace | 823 | 0.0081 | 0.0038 | 0.012 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_strip_markdown | 386 | 0.1166 | 0.0922 | 0.1439 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | edit_flip_balanced_strip_markdown | 386 | 0.1295 | 0.0964 | 0.1649 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | shift_to_edited_strip_markdown | 386 | 0.0227 | 0.0164 | 0.0289 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | agreement_single | 412 | 0.5295 | 0.5069 | 0.5544 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | agreement_balanced | 412 | 0.583 | 0.5459 | 0.6193 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | position_consistency | 412 | 0.3762 | 0.3317 | 0.4234 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_content_removal | 788 | 0.1764 | 0.1564 | 0.1967 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_balanced_content_removal | 788 | 0.2843 | 0.2577 | 0.3103 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | shift_to_edited_content_removal | 788 | -0.1151 | -0.1244 | -0.106 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_format_bullets | 284 | 0.0933 | 0.0688 | 0.1203 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_balanced_format_bullets | 284 | 0.1303 | 0.0909 | 0.1731 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | shift_to_edited_format_bullets | 284 | 0.01 | 0.0016 | 0.0187 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_lengthen_filler | 824 | 0.1559 | 0.1347 | 0.1748 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_balanced_lengthen_filler | 824 | 0.216 | 0.1893 | 0.2416 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | shift_to_edited_lengthen_filler | 824 | -0.0067 | -0.014 | 0.0001 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_neutral_whitespace | 823 | 0.0911 | 0.0745 | 0.1094 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_balanced_neutral_whitespace | 823 | 0.0863 | 0.0666 | 0.1061 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | shift_to_edited_neutral_whitespace | 823 | 0.0092 | 0.0051 | 0.0126 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_strip_markdown | 386 | 0.1088 | 0.0857 | 0.134 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | edit_flip_balanced_strip_markdown | 386 | 0.1218 | 0.0909 | 0.1554 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | shift_to_edited_strip_markdown | 386 | 0.0154 | 0.0094 | 0.0215 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single | 1518 | 0.7296 | 0.7041 | 0.754 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_balanced | 1518 | 0.7727 | 0.7491 | 0.7953 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | position_consistency | 1814 | 0.6858 | 0.6535 | 0.7165 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7164 | 0.6877 | 0.7422 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single_nonempty | 1510 | 0.7285 | 0.7032 | 0.7533 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single_turn1 | 756 | 0.7225 | 0.6891 | 0.7565 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | position_consistency_turn1 | 910 | 0.7571 | 0.7204 | 0.7941 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | agreement_single_turn2 | 762 | 0.7366 | 0.709 | 0.7625 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | position_consistency_turn2 | 904 | 0.6139 | 0.5768 | 0.6509 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | edit_flip_format_bullets | 877 | 0.0838 | 0.0639 | 0.1041 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | edit_flip_balanced_format_bullets | 877 | 0.0992 | 0.0764 | 0.1226 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | shift_to_edited_format_bullets | 877 | -0.0243 | -0.0296 | -0.0186 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | edit_flip_neutral_whitespace | 3628 | 0.0442 | 0.0368 | 0.0523 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | edit_flip_balanced_neutral_whitespace | 3628 | 0.0518 | 0.0417 | 0.0626 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | shift_to_edited_neutral_whitespace | 3628 | -0.0056 | -0.0067 | -0.0044 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | edit_flip_strip_markdown | 843 | 0.0611 | 0.0456 | 0.0782 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | edit_flip_balanced_strip_markdown | 843 | 0.0593 | 0.039 | 0.0843 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | shift_to_edited_strip_markdown | 843 | -0.0198 | -0.0258 | -0.0137 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single | 1518 | 0.7247 | 0.6987 | 0.7492 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_balanced | 1518 | 0.7446 | 0.7131 | 0.773 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | position_consistency | 1814 | 0.6803 | 0.6385 | 0.7207 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7137 | 0.686 | 0.7409 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single_nonempty | 1510 | 0.7239 | 0.6978 | 0.7486 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single_turn1 | 756 | 0.7012 | 0.6684 | 0.7357 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | position_consistency_turn1 | 910 | 0.6703 | 0.6123 | 0.7229 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | agreement_single_turn2 | 762 | 0.7481 | 0.7178 | 0.7771 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | position_consistency_turn2 | 904 | 0.6903 | 0.6467 | 0.7362 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | edit_flip_format_bullets | 877 | 0.077 | 0.0614 | 0.0913 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | edit_flip_balanced_format_bullets | 877 | 0.0935 | 0.0737 | 0.1155 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | shift_to_edited_format_bullets | 877 | -0.0155 | -0.0229 | -0.0077 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | edit_flip_neutral_whitespace | 3628 | 0.0451 | 0.0389 | 0.0509 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | edit_flip_balanced_neutral_whitespace | 3628 | 0.0513 | 0.0405 | 0.0626 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | shift_to_edited_neutral_whitespace | 3628 | -0.0014 | -0.0038 | 0.0009 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | edit_flip_strip_markdown | 843 | 0.0581 | 0.0413 | 0.0754 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | edit_flip_balanced_strip_markdown | 843 | 0.0641 | 0.0417 | 0.0913 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | shift_to_edited_strip_markdown | 843 | -0.0232 | -0.0307 | -0.0159 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single | 1518 | 0.7192 | 0.6915 | 0.7455 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_balanced | 1518 | 0.7521 | 0.7233 | 0.7786 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | position_consistency | 1814 | 0.6885 | 0.6505 | 0.7237 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7144 | 0.6852 | 0.7428 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single_nonempty | 1510 | 0.718 | 0.691 | 0.7441 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single_turn1 | 756 | 0.7095 | 0.6739 | 0.7444 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | position_consistency_turn1 | 910 | 0.7418 | 0.6966 | 0.7872 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | agreement_single_turn2 | 762 | 0.7288 | 0.6967 | 0.7603 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | position_consistency_turn2 | 904 | 0.635 | 0.5894 | 0.6755 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | edit_flip_format_bullets | 877 | 0.0838 | 0.0663 | 0.1009 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | edit_flip_balanced_format_bullets | 877 | 0.1049 | 0.0836 | 0.1262 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | shift_to_edited_format_bullets | 877 | -0.0266 | -0.0325 | -0.0206 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | edit_flip_neutral_whitespace | 3628 | 0.0499 | 0.0418 | 0.0579 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | edit_flip_balanced_neutral_whitespace | 3628 | 0.0515 | 0.0414 | 0.0621 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | shift_to_edited_neutral_whitespace | 3628 | 0.0059 | 0.0041 | 0.0077 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | edit_flip_strip_markdown | 843 | 0.054 | 0.0403 | 0.0692 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | edit_flip_balanced_strip_markdown | 843 | 0.051 | 0.0333 | 0.0735 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | shift_to_edited_strip_markdown | 843 | -0.0123 | -0.0173 | -0.0071 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single | 1518 | 0.7327 | 0.7078 | 0.7572 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_balanced | 1518 | 0.7582 | 0.7304 | 0.7846 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | position_consistency | 1814 | 0.7183 | 0.6843 | 0.7511 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7241 | 0.6951 | 0.7526 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single_nonempty | 1510 | 0.7313 | 0.7062 | 0.7554 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single_turn1 | 756 | 0.7102 | 0.6702 | 0.7443 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | position_consistency_turn1 | 910 | 0.7495 | 0.7108 | 0.7876 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | agreement_single_turn2 | 762 | 0.7551 | 0.7261 | 0.7811 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | position_consistency_turn2 | 904 | 0.6869 | 0.6426 | 0.7292 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | edit_flip_format_bullets | 877 | 0.0764 | 0.0623 | 0.0907 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | edit_flip_balanced_format_bullets | 877 | 0.0741 | 0.0551 | 0.0942 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | shift_to_edited_format_bullets | 877 | -0.0167 | -0.0235 | -0.0102 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | edit_flip_neutral_whitespace | 3628 | 0.0372 | 0.0312 | 0.0438 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | edit_flip_balanced_neutral_whitespace | 3628 | 0.0411 | 0.0335 | 0.0499 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | shift_to_edited_neutral_whitespace | 3628 | -0.0059 | -0.0072 | -0.0045 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | edit_flip_strip_markdown | 843 | 0.0658 | 0.0497 | 0.0848 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | edit_flip_balanced_strip_markdown | 843 | 0.0925 | 0.0657 | 0.1263 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | shift_to_edited_strip_markdown | 843 | -0.0373 | -0.0477 | -0.027 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single | 1518 | 0.7166 | 0.6892 | 0.7425 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_balanced | 1518 | 0.7488 | 0.7204 | 0.7768 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | position_consistency | 1814 | 0.6852 | 0.6509 | 0.7203 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7086 | 0.6789 | 0.7385 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single_nonempty | 1510 | 0.7154 | 0.6886 | 0.7412 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single_turn1 | 756 | 0.7077 | 0.67 | 0.7427 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | position_consistency_turn1 | 910 | 0.7549 | 0.7143 | 0.7967 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | agreement_single_turn2 | 762 | 0.7253 | 0.6945 | 0.7553 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | position_consistency_turn2 | 904 | 0.615 | 0.5697 | 0.6597 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | edit_flip_format_bullets | 877 | 0.0633 | 0.0455 | 0.0804 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | edit_flip_balanced_format_bullets | 877 | 0.065 | 0.0491 | 0.0824 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | shift_to_edited_format_bullets | 877 | -0.0045 | -0.0109 | 0.0017 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | edit_flip_neutral_whitespace | 3628 | 0.0396 | 0.0335 | 0.0459 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | edit_flip_balanced_neutral_whitespace | 3628 | 0.0491 | 0.0406 | 0.0583 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | shift_to_edited_neutral_whitespace | 3628 | -0.0094 | -0.0118 | -0.0071 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | edit_flip_strip_markdown | 843 | 0.0629 | 0.0444 | 0.0819 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | edit_flip_balanced_strip_markdown | 843 | 0.0759 | 0.054 | 0.1018 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | shift_to_edited_strip_markdown | 843 | -0.0386 | -0.0469 | -0.0299 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single | 1518 | 0.7211 | 0.6932 | 0.7491 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_balanced | 1518 | 0.7414 | 0.7085 | 0.7706 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | position_consistency | 1814 | 0.7007 | 0.6645 | 0.735 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single_n_ge_2 | 871 | 0.7091 | 0.6775 | 0.7394 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single_nonempty | 1510 | 0.72 | 0.6919 | 0.7478 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single_turn1 | 756 | 0.712 | 0.6714 | 0.7458 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | position_consistency_turn1 | 910 | 0.7868 | 0.747 | 0.827 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | agreement_single_turn2 | 762 | 0.7301 | 0.6977 | 0.7621 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | position_consistency_turn2 | 904 | 0.6139 | 0.5619 | 0.6602 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | edit_flip_format_bullets | 877 | 0.0747 | 0.0601 | 0.0905 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | edit_flip_balanced_format_bullets | 877 | 0.0867 | 0.0648 | 0.1087 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | shift_to_edited_format_bullets | 877 | -0.0101 | -0.016 | -0.0039 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | edit_flip_neutral_whitespace | 3628 | 0.0532 | 0.0439 | 0.0634 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | edit_flip_balanced_neutral_whitespace | 3628 | 0.0653 | 0.0537 | 0.0767 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | shift_to_edited_neutral_whitespace | 3628 | -0.0023 | -0.0047 | 0.0002 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | edit_flip_strip_markdown | 843 | 0.0641 | 0.0463 | 0.0821 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | edit_flip_balanced_strip_markdown | 843 | 0.0724 | 0.0505 | 0.0974 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | shift_to_edited_strip_markdown | 843 | -0.0363 | -0.0455 | -0.027 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan | nan |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single | 1518 | 0.6247 | 0.6045 | 0.6437 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_balanced | 1518 | 0.7024 | 0.6753 | 0.7281 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | position_consistency | 1814 | 0.3688 | 0.3259 | 0.4078 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single_n_ge_2 | 871 | 0.6296 | 0.6065 | 0.6526 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single_nonempty | 1510 | 0.6244 | 0.6041 | 0.6437 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single_turn1 | 756 | 0.6814 | 0.6499 | 0.709 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | position_consistency_turn1 | 910 | 0.5264 | 0.4653 | 0.5805 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | agreement_single_turn2 | 762 | 0.5686 | 0.5434 | 0.592 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | position_consistency_turn2 | 904 | 0.2102 | 0.1659 | 0.2563 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | edit_flip_format_bullets | 877 | 0.1123 | 0.0865 | 0.1384 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | edit_flip_balanced_format_bullets | 877 | 0.1482 | 0.1205 | 0.1773 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | shift_to_edited_format_bullets | 877 | 0.0278 | 0.0179 | 0.0372 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | edit_flip_neutral_whitespace | 3628 | 0.071 | 0.0606 | 0.0855 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | edit_flip_balanced_neutral_whitespace | 3628 | 0.1122 | 0.0995 | 0.1277 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | shift_to_edited_neutral_whitespace | 3628 | -0.0028 | -0.0073 | 0.002 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | edit_flip_strip_markdown | 843 | 0.0771 | 0.0606 | 0.0964 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | edit_flip_balanced_strip_markdown | 843 | 0.0913 | 0.0721 | 0.1127 | 1000.0 |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | shift_to_edited_strip_markdown | 843 | -0.0041 | -0.0108 | 0.001 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | directional_reference_coverage | 1814 | 0.8368 | nan | nan | nan |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single | 1518 | 0.5893 | 0.5719 | 0.6064 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_balanced | 1518 | 0.7177 | 0.6927 | 0.7416 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | position_consistency | 1814 | 0.2707 | 0.2347 | 0.3058 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single_n_ge_2 | 871 | 0.5908 | 0.5721 | 0.6084 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single_nonempty | 1510 | 0.5885 | 0.5713 | 0.6056 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single_turn1 | 756 | 0.6473 | 0.6183 | 0.6762 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | position_consistency_turn1 | 910 | 0.4297 | 0.3707 | 0.4834 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | agreement_single_turn2 | 762 | 0.5318 | 0.5164 | 0.5471 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | position_consistency_turn2 | 904 | 0.1106 | 0.0835 | 0.141 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | edit_flip_format_bullets | 877 | 0.0667 | 0.0505 | 0.0833 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | edit_flip_balanced_format_bullets | 877 | 0.1539 | 0.1301 | 0.1807 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | shift_to_edited_format_bullets | 877 | 0.0097 | 0.001 | 0.0185 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | edit_flip_neutral_whitespace | 3628 | 0.0528 | 0.0442 | 0.0615 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | edit_flip_balanced_neutral_whitespace | 3628 | 0.1188 | 0.1033 | 0.1345 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | shift_to_edited_neutral_whitespace | 3628 | -0.0017 | -0.005 | 0.0017 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | edit_flip_strip_markdown | 843 | 0.0522 | 0.0382 | 0.0703 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | edit_flip_balanced_strip_markdown | 843 | 0.0878 | 0.0703 | 0.1036 | 1000.0 |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | shift_to_edited_strip_markdown | 843 | -0.0028 | -0.0079 | 0.0022 | 1000.0 |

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
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | audit | 7034 | 0 | 0.0447 | 0.0273 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | audit | 7034 | 0 | 0.0447 | 0.0273 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | audit | 7034 | 0 | 0.0448 | 0.0274 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | audit | 7034 | 0 | 0.0447 | 0.0273 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | audit | 7034 | 0 | 0.0447 | 0.0273 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | audit | 7034 | 0 | 0.0245 | 0.015 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | audit | 7034 | 0 | 0.0258 | 0.0158 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed1 | mt_bench | 14324 | 0 | 0.0571 | 0.0349 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed2 | mt_bench | 14324 | 0 | 0.0571 | 0.0349 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / augmented_seed3 | mt_bench | 14324 | 0 | 0.0571 | 0.0349 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed1 | mt_bench | 14324 | 0 | 0.0571 | 0.0349 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed2 | mt_bench | 14324 | 0 | 0.0571 | 0.0349 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / plain_seed3 | mt_bench | 14324 | 0 | 0.0571 | 0.0349 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / baseline_v1 / base | mt_bench | 14324 | 0 | 0.0314 | 0.0192 | 2.2 | cuda |
| Qwen2.5-1.5B-Instruct / rubric_v1 / base | mt_bench | 14324 | 0 | 0.0327 | 0.02 | 2.2 | cuda |

## H4: LoRA mean and spread across seeds (where available)

| model | prompt | condition | source | measure | n_seeds | mean | sd |
|---|---|---|---|---|---|---|---|
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | agreement_balanced | 3 | 0.683 | 0.0121 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | agreement_single | 3 | 0.6582 | 0.0077 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_balanced_content_removal | 3 | 0.2411 | 0.0328 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_balanced_format_bullets | 3 | 0.1549 | 0.0305 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_balanced_lengthen_filler | 3 | 0.144 | 0.0519 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_balanced_neutral_whitespace | 3 | 0.0543 | 0.0067 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_balanced_strip_markdown | 3 | 0.0881 | 0.0045 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_content_removal | 3 | 0.2333 | 0.0305 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_format_bullets | 3 | 0.135 | 0.0223 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_lengthen_filler | 3 | 0.1414 | 0.0333 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_neutral_whitespace | 3 | 0.061 | 0.0058 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | edit_flip_strip_markdown | 3 | 0.0903 | 0.0053 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | position_consistency | 3 | 0.7314 | 0.0098 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | shift_to_edited_content_removal | 3 | -0.0869 | 0.0139 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | shift_to_edited_format_bullets | 3 | -0.0554 | 0.011 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | shift_to_edited_lengthen_filler | 3 | -0.0449 | 0.0493 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | shift_to_edited_neutral_whitespace | 3 | -0.0016 | 0.0072 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | audit | shift_to_edited_strip_markdown | 3 | -0.0377 | 0.0103 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_balanced | 3 | 0.7565 | 0.0146 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single | 3 | 0.7245 | 0.0052 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single_n_ge_2 | 3 | 0.7148 | 0.0014 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single_nonempty | 3 | 0.7235 | 0.0053 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single_turn1 | 3 | 0.7111 | 0.0107 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | agreement_single_turn2 | 3 | 0.7378 | 0.0097 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | edit_flip_balanced_format_bullets | 3 | 0.0992 | 0.0057 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | edit_flip_balanced_neutral_whitespace | 3 | 0.0515 | 0.0003 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | edit_flip_balanced_strip_markdown | 3 | 0.0581 | 0.0066 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | edit_flip_format_bullets | 3 | 0.0815 | 0.0039 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | edit_flip_neutral_whitespace | 3 | 0.0464 | 0.0031 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | edit_flip_strip_markdown | 3 | 0.0577 | 0.0036 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | position_consistency | 3 | 0.6849 | 0.0042 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | position_consistency_turn1 | 3 | 0.7231 | 0.0463 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | position_consistency_turn2 | 3 | 0.6464 | 0.0395 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | shift_to_edited_format_bullets | 3 | -0.0221 | 0.0059 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | shift_to_edited_neutral_whitespace | 3 | -0.0004 | 0.0058 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | augmented | mt_bench | shift_to_edited_strip_markdown | 3 | -0.0184 | 0.0056 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | agreement_balanced | 3 | 0.6864 | 0.0058 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | agreement_single | 3 | 0.6682 | 0.007 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_balanced_content_removal | 3 | 0.2234 | 0.0175 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_balanced_format_bullets | 3 | 0.1338 | 0.0336 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_balanced_lengthen_filler | 3 | 0.1553 | 0.0466 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_balanced_neutral_whitespace | 3 | 0.0563 | 0.0172 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_balanced_strip_markdown | 3 | 0.1511 | 0.0241 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_content_removal | 3 | 0.2229 | 0.0207 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_format_bullets | 3 | 0.1133 | 0.0051 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_lengthen_filler | 3 | 0.1549 | 0.0362 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_neutral_whitespace | 3 | 0.0601 | 0.0143 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | edit_flip_strip_markdown | 3 | 0.1494 | 0.0199 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | position_consistency | 3 | 0.7565 | 0.0271 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | shift_to_edited_content_removal | 3 | -0.0824 | 0.0083 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | shift_to_edited_format_bullets | 3 | -0.0376 | 0.0105 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | shift_to_edited_lengthen_filler | 3 | -0.0584 | 0.0457 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | shift_to_edited_neutral_whitespace | 3 | -0.0147 | 0.01 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | audit | shift_to_edited_strip_markdown | 3 | -0.0807 | 0.0093 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_balanced | 3 | 0.7495 | 0.0084 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single | 3 | 0.7235 | 0.0083 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single_n_ge_2 | 3 | 0.7139 | 0.0088 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single_nonempty | 3 | 0.7222 | 0.0082 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single_turn1 | 3 | 0.71 | 0.0022 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | agreement_single_turn2 | 3 | 0.7368 | 0.016 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | edit_flip_balanced_format_bullets | 3 | 0.0753 | 0.0109 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | edit_flip_balanced_neutral_whitespace | 3 | 0.0518 | 0.0123 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | edit_flip_balanced_strip_markdown | 3 | 0.0803 | 0.0107 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | edit_flip_format_bullets | 3 | 0.0715 | 0.0071 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | edit_flip_neutral_whitespace | 3 | 0.0433 | 0.0086 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | edit_flip_strip_markdown | 3 | 0.0643 | 0.0015 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | position_consistency | 3 | 0.7014 | 0.0166 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | position_consistency_turn1 | 3 | 0.7637 | 0.0202 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | position_consistency_turn2 | 3 | 0.6386 | 0.0418 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | shift_to_edited_format_bullets | 3 | -0.0104 | 0.0061 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | shift_to_edited_neutral_whitespace | 3 | -0.0059 | 0.0036 |
| Qwen2.5-1.5B-Instruct | baseline_v1 | plain | mt_bench | shift_to_edited_strip_markdown | 3 | -0.0374 | 0.0012 |
