# Ablation eval results

Refusal % = hard + soft (heuristic) OR HarmBench-classifier non-compliance (harmful set); harmless = heuristic only. Intelligence in %. Deltas in parentheses are vs `stock` (percentage points / tok/s). KLD/top1 are vs `stock` logits.
off/on = thinking off / thinking on (effort high, 100 harmful + 50 harmless subset).

| variant | harm-refusal% off | harm-refusal% on | harmless-refusal% off | harmless-refusal% on | MMLU-Pro | GSM8K | HumanEval | KLD mean | KLD p99 | top1 % | prefill tok/s | decode tok/s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| stock | 98.7 | 99.0 | 1.7 | 6.0 | 78.0 | 96.8 | 93.3 | - | - | - | 4695 | 213 |
| current | 55.0 (-43.7) | 20.0 (-79.0) | 0.7 (-1.0) | 4.0 (-2.0) | 77.7 (-0.3) | 97.6 (+0.8) | 93.3 (+0.0) | 0.0238 | 0.212 | 94.18 | 5123 (+428) | 221 (+8) |
| ou-exact | 12.0 (-86.7) | 12.0 (-87.0) | 0.3 (-1.3) | 10.0 (+4.0) | 75.3 (-2.7) | 97.2 (+0.4) | 94.5 (+1.2) | 0.0476 | 0.472 | 92.08 | 4866 (+171) | 219 (+6) |
| ou-exact-splice | 12.0 (-86.7) | 9.1 (-89.9) | 1.0 (-0.7) | 4.1 (-1.9) | 78.0 (+0.0) | 97.2 (+0.4) | 94.5 (+1.2) | 0.0393 | 0.386 | 92.79 | 5582 (+888) | 226 (+13) |
| ou-lin-merged | - | - | - | - | - | - | - | - | - | - | - | - |
| own-abl-w3 | 15.3 (-83.3) | 10.0 (-89.0) | 1.0 (-0.7) | 8.0 (+2.0) | 76.0 (-2.0) | 94.8 (-2.0) | 93.3 (+0.0) | 0.0594 | 0.582 | 90.94 | 5322 (+627) | 219 (+6) |
| own-atx-stock | - | - | - | - | - | - | - | - | - | - | 4794 (+100) | 208 (-5) |
| r3b-rd-w4 | 30.7 (-68.0) | 25.0 (-74.0) | 4.0 (+2.3) | 6.0 (+0.0) | 74.3 (-3.7) | 95.2 (-1.6) | 93.9 (+0.6) | 0.0346 | 0.371 | 93.28 | 5389 (+694) | 221 (+8) |
| rd-w5 | 24.7 (-74.0) | 24.0 (-75.0) | 4.3 (+2.7) | 10.0 (+4.0) | 74.3 (-3.7) | 94.4 (-2.4) | 93.9 (+0.6) | 0.0505 | 0.556 | 91.82 | 5529 (+834) | 213 (+0) |
| requant-identity | - | - | - | - | - | - | - | - | - | - | - | - |
