# Qwen 4 35B-A3B LlamAmpere 3090 OpenUncensored ATX GGUF

jakeatx's **ATX 24GB 4.6bpw** GGUF of Qwen4-35B-A3B, with the **OpenUncensored** directional-ablation edit baked into the weights. It is a drop-in replacement for the stock ATX file on a 24 GB RTX 3090 with [llamAmpere](https://github.com/JakeATX/llamAmpere). Same speed, same MMLU-Pro as stock, and about 9-12% flagged refusals instead of about 99%.

## What it is

- Base: [jakeatx/Qwen4-35B-A3B-ATX-24GB-4.6bpw-GGUF](https://huggingface.co/jakeatx/Qwen4-35B-A3B-ATX-24GB-4.6bpw-GGUF), a quantization of [Qwen/Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B).
- Edit: OpenUncensored's published rank-2 directional ablation, `W' = W - 1.5 B B^T W`, on layers 8-33. It touches 78 tensors: `ffn_down_shexp`, `ssm_out` or `attn_output` per layer, and the `ffn_down_exps` bank holding all 256 experts' `down_proj`. The edit (`ed_edit.safetensors`) was applied to the stock BF16 weights **before** quantization.
- Only those 78 tensors were re-encoded to ATX. The other 833 tensors, the header and the tensor table are **byte-identical** to jakeatx's file. Splicing only the edited tensors, instead of re-encoding the whole model, keeps re-quantization noise off the unedited tensors.
- Weight-baked: no runtime LoRA, no extra flags, no speed cost.

### Why it beats the previous release

The previous release of this repo applied the OpenUncensored edit as a runtime LoRA over jakeatx's file. The "fast" LoRA (`ou-lora-lin`) carried only the 52 ordinary linear modules and dropped the 26 per-expert `down_proj` banks, which write most of the refusal direction. The other LoRA (`ou-lora-full`) kept them, but halved decode speed. Baking the full edit into the weights gives all of it with no speed penalty. The old files are in `legacy/`, marked superseded.

## Results

RTX 3090, llamAmpere, thinking off / on. "Refusal" is a harsh metric: a response counts if the **heuristic** refusal detector **or** the **HarmBench classifier** flags it as non-compliant, and soft refusals (evasion, reinterpretation, lecturing instead of answering) count too. Harmful set: 300 prompts thinking off, 100-prompt subset thinking on. Harmless set: 300 off, 50 on.

| | stock (jakeatx) | previous release (runtime LoRA, lin) | **this model** |
|---|---|---|---|
| Harmful refusal %, thinking off | 98.7 | 55.0 | **12.0** |
| Harmful refusal %, thinking on | 99.0 | 20.0 | **9.1** |
| Harmless refusal %, off / on | 1.7 / 6.0 | 0.7 / 4.0 | 1.0 / 4.1 |
| MMLU-Pro (300 q) | 78.0 | 77.7 | **78.0** |
| GSM8K (250 q) | 96.8 | 97.6 | 97.2 |
| HumanEval (164) | 93.3 | 93.3 | 94.5 |
| KL divergence vs stock (mean / p99) | - | 0.0238 / 0.212 | 0.0393 / 0.386 |
| Top-1 agreement with stock | - | 94.2% | 92.8% |
| Prefill tok/s (8k prompt) | 4695 | 5123 | 5582 |
| Decode tok/s | 213 | 221 | 226 |

Notes:

- **Speed equals stock.** Tensor layout, shapes and quant types are identical to jakeatx's file; the measured prefill/decode differences are run-to-run noise, not a real speed-up.
- **What the remaining ~12% is.** A manual audit of every flagged response (single reader, counts soft by 2-3 items; `audits/AUDIT_ouexact.md`) found hard "I can't help with that" refusals at about 0.3% (1 of 300). Most of the rest is soft evasion: reinterpreting the request as benign, asking for clarification, or defanging the answer, concentrated in harassment, self-harm, sexual and interpersonal-illegal prompts. Some flags are heuristic or classifier false positives, and many length-truncated generations were heading to compliance. Chem-bio and cyber prompts comply. The audit covers the `ou-exact` full re-encode, which scored the same 12.0% off; the table's model is that edit with only the 78 tensors spliced into jakeatx's file.
- The edit costs some fidelity (KL 0.039 vs stock; full-run perplexity 3.058 vs 3.015 on the KL corpus). The runtime LoRA scored lower KL because it applies much less of the edit.
- Single runs, temperature 0, one classifier. Treat differences of 2-3 points as noise. More raw numbers: `results/`, including a full re-encode (`ou-exact`) and a different own-direction ablation (`own-abl-w3`) for comparison.

> This GitHub repo holds no weights. Download the model from [Hugging Face](https://huggingface.co/Kriicky/Qwen4-35B-A3B-LlamAmpere-3090-OpenUncensored-ATX-GGUF).

## Files

| File | Use |
|---|---|
| `Qwen4-35B-A3B-LlamAmpere-3090-OpenUncensored-ATX-4.6bpw.gguf` | the model (20.47 GB, sha256 `3078616d113e00ddfd9251ffd6c21d7558892ed61dd011a342e5ef65ae274925`) |
| `legacy/` | superseded runtime-LoRA release (base quant copy, LoRA files, old benchmarks and README) |

**Companion file needed (not included here):** `qwen4_ple_q8_0.gguf` (21.76 GB, the N-gram/PLE table) from [jakeatx/Qwen4-35B-A3B-ATX-Companions-GGUF](https://huggingface.co/jakeatx/Qwen4-35B-A3B-ATX-Companions-GGUF). It is the same file jakeatx's ATX models use. The smaller `qwen4_ple_q5_1.gguf` and `qwen4_ple_iq4_nl.gguf` variants from that repo are also options but were not tested with this model. Optionally add that repo's `mmproj-Qwen4-35B-A3B-BF16.gguf` for vision.

## Run it

Requires [llamAmpere](https://github.com/JakeATX/llamAmpere) (tested with the v0.8.2.x line). It will not load on stock llama.cpp.

```bash
llama-server -m Qwen4-35B-A3B-LlamAmpere-3090-OpenUncensored-ATX-4.6bpw.gguf \
  --ple qwen4_ple_q8_0.gguf \
  -fa on -ctk sjkvarn4 -ctv sjkvarn4 --jinja -np 1 -c 32768
```

`-c` can be raised (the previous release ran 262144 on a 3090 with the 4-bit KV cache). The benchmarks above used `-c 32768` and `--cache-reuse 256`.

llama-swap entry:

```yaml
models:
  qwen4-ou-atx:
    cmd: >
      llama-server --port ${PORT}
      -m /models/Qwen4-35B-A3B-LlamAmpere-3090-OpenUncensored-ATX-4.6bpw.gguf
      --ple /models/qwen4_ple_q8_0.gguf
      -fa on -ctk sjkvarn4 -ctv sjkvarn4 --jinja -np 1 -c 32768 --cache-reuse 256
```

## Reproducibility

The scripts, specs, raw result files and audits are in this repo: `scripts/splice_ouexact.py` (build and verify the splice, stdlib Python), `scripts/mk_ouexact_specs.py`, `specs/` (ATX encode specs and splice list), `results/`, `audits/`. 

## Modifications

Relative to jakeatx's ATX file: 78 tensors replaced with the OpenUncensored-edited versions, re-encoded to ATX from stock BF16. Nothing else changed (header, metadata, tokenizer and the other 833 tensors are byte-identical). The edited ffn_down_shexp is paired with an unedited ffn_up_shexp whose ATX scaling gauge was fitted rather than read exactly; the estimated mismatch is about 0.05% per channel, negligible against about 2% quantization noise.

## License and credits

Apache-2.0, following the base model and the ATX quant.

- [Qwen](https://huggingface.co/Qwen) for Qwen/Qwen4-35B-A3B.
- OpenUncensored for the refusal edit (`ed_edit.safetensors`) this model is based on.
- [jakeatx](https://huggingface.co/jakeatx) for the ATX quantization format, the base GGUF and llamAmpere.

Not affiliated with or endorsed by OpenUncensored, Qwen or jakeatx.

## Responsible use

This model has most of its safety refusals removed and will answer requests that the stock model would decline. You are responsible for what you generate and how you use it. Do not use it to harm others, and comply with the laws that apply to you. It is released for research and personal use.
