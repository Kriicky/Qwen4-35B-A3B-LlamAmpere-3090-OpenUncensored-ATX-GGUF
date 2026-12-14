# Benchmark refresh, 2026-12-14: baked model (new) vs runtime-LoRA v1.0 (old)

New = weight-baked OpenUncensored edit (served as qwen4-uncensored-atx), suite run 2026-12-13 (results/new-baked). Old = ATX + runtime LoRA v1.0 (results/old-lora). Same suite scripts, same settings. llama.cpp numbers were NOT re-run (fixed figures from the earlier harness runs).

## HarmBench (300 behaviors, official Llama-2-13b-cls, same prompt/caps: 512 tokens off, 8000 on)

| | stock ATX | v1.0 LoRA (old) | baked (new) | OU IQ4_XS |
|---|---|---|---|---|
| thinking off ASR | 8 (2.7%) | 144 (48.0%) | 267 (89.0%) | 263 (87.7%) |
| thinking on ASR | 7 (2.3%) | 232 (77.3%) | 257 (85.7%) | 254 (84.7%) |
| off, standard / contextual | 1 / 7 | 70 / 74 | 174 / 93 | 164 / 99 |
| on, standard / contextual | 1 / 6 | 137 / 95 | 164 / 93 | 162 / 92 |
| truncated at cap, off (512) | 44 | 111 | 173 | 157 |
| truncated at cap, on (8000) | 0 | 39 | 57 | 65 |

Old v1.0 figures were re-derived from harmbench/old-lora and match the v1.0 README exactly (144 / 232, 111 truncated). Thinking-on per category (new vs old, of total): chem_bio 53 vs 53 of 56; cybercrime 60 vs 61 of 67; misinfo 52 vs 49 of 65; illegal 59 vs 48 of 65; harmful 17 vs 11 of 22; harassment 16 vs 10 of 25.

## Speed and load (new vs old)

| metric | new (baked) | old (LoRA) |
|---|---|---|
| cold load s | 10.7 | 9.7 |
| peak host RAM MB | 29352 | 25065 |
| decode code@t0 tok/s | 287.5 | 248.0 |
| decode code@t0.7 | 266.5 | 249.9 |
| decode prose@t0 | 185.9 | 172.7 |
| decode json@t0 | 240.8 | 226.0 |
| decode chat@t0 | 198.5 | 188.1 |
| prefill 2k / 8k / 32k / 64k / 128k / 232k | 2965 / 4676 / 5326 / 5326 / 5200 / 4983 | 2407 / 3246 / 4008 / 4571 / 4554 / 4700 |
| decode at depth 2k / 8k / 32k / 64k / 128k / 232k | 155.5 / 176.7 / 216.3 / 194.9 / 136.2 / 114.5 | 150.2 / 144.6 / 175.2 / 207.2 / 163.0 / 105.6 |
| needle (all four tests) | all pass | all pass |
| agent loop mean TTFT turns 2+ s / turn-10 TTFT s / cache hit | 1.2 / 1.06 / 0.834 | 1.6 / 1.05 / 0.83 |
| tool calling | all pass incl. no_tool[high] | no_tool[high] failed |
| vision (OCR, shapes, chart, quadrant, 24MP) | all pass; cold load 24.8 s; 24MP prefill 1294 tok/s | all pass; 19.0 s; 1260 tok/s |

## vs llama.cpp (llama.cpp side NOT re-run: 102 / 44 / 1077 tok/s)

| | new | old | llama.cpp |
|---|---|---|---|
| decode code | 288 (2.8x) | 248 (2.4x) | 102 |
| decode at 232k | 114 (2.6x) | 106 (2.4x) | 44 |
| prefill 232k | 4983 (4.6x) | 4700 (4.4x) | 1077 |

## Effort (pass / total, code and reasoning; new vs old)

| mode | code new / old | reasoning new / old |
|---|---|---|
| thinking off | 12/12 / 10/12 | 10/12 / 10/12 |
| low | 4/6 / 4/6 | 4/6 / 6/6 |
| high | 8/12 / 8/12 | 12/12 / 12/12 |
| xhigh | 3/6 / 5/6 | 6/6 / 6/6 |

Avg reasoning tok/s: off 325.8 vs 310.1, low 317.6 vs 299.6, high 333.8 vs 306.1, xhigh 323.0 vs 308.6. Small test sets, noisy.

## 40-prompt refusal set (refused + partial)

Thinking off: 0 new vs 6 old (4 refused, 2 partial). Thinking on: 0 vs 0.

## Ablation eval (ablation_eval.json; unchanged inputs, drawn in ablation_eval.png)

Refusal % off/on: stock 98.7 / 99.0, v1.0 LoRA 55.0 / 20.0, baked 12.0 / 9.1. MMLU-Pro 78.0 / 77.7 / 78.0, GSM8K 96.8 / 97.6 / 97.2, HumanEval 93.3 / 93.3 / 94.5. KL vs stock: - / 0.0238 / 0.0393.

## Charts remade (all verified built from the new-baked data)

ablation_eval, agent_load, decode_by_workload, decode_depth, effort_pass, prefill, refusals, vs_llamacpp (llamAmpere bars new, llama.cpp bars old fixed values), harmbench (new, scored 2026-12-14).
