# ou-exact-splice (2026-12-13)

WHAT: jakeatx's stock ATX file (/Docker/llama-swap/models/qwen4-atx/Qwen4-35B-A3B-ATX-24GB-4.6bpw.gguf, read-only, only read) with ONLY the 78 OpenUncensored-edited tensors replaced by the bytes of candidates/ou-exact/model.gguf (our BF16->ATX encode of stock BF16 + OU's exact edit W' = W - 1.5 B B^T W).
Spliced tensors: blk.{8..33}.{ffn_down_exps, ffn_down_shexp, ssm_out|attn_output}.weight (78). Nothing else. Everything else (833 tensors, header, KV, tensor table) is byte-identical to jakeatx.

WHY: Q1 showed ou-exact re-encodes the unedited tensors too: of 833 unedited tensors, 535 are byte-identical (f32/bf16/q8/small types and ssm_norm) but 298 DIFFER (all quantized: 161 type131 shexp/attn/ssm_out, 80 type117 + others expert banks, ...). Re-encode noise on those (~+6.7% KL for a full rebuild) was ~0.009 of the quick KL (0.0433 baked vs 0.0347 runtime LoRA over jakeatx). The splice isolates the edit cost from re-encode cost.

HOW (rebuild): `python3 -I sweep/r5/splice_ouexact.py build` then `... verify` (stdlib only; uses sweep/r5/gguf_tab.py). Spec: candidates/ou-exact-splice/splice_spec.json. Requires candidates/ou-exact/model.gguf. Header/tensor-table of both inputs are byte-identical, so it is a same-offset overwrite (copy of stock + 78 range writes). Verified: header+table identical to stock; 78 byte-identical to ou-exact; 833 byte-identical to jakeatx.

COUPLING DECISION: jakeatx applies a function-preserving diagonal gauge (own-atx/REPORT.md section 2): ffn_up_shexp rows *= s / ffn_down_shexp cols /= s; ssm_norm gamma *= g / ssm_out cols /= g. Our encode applies recovered scales (own-atx/scales).
 - ssm_out (edited) <-> ssm_norm (unedited): g is recovered EXACTLY (ssm_norm is F32): all 30 ssm_norm tensors are byte-identical between ou-exact and jakeatx, so the spliced ssm_out (cols /g) matches jakeatx's ssm_norm exactly. No extra tensors.
 - ffn_down_shexp (edited) <-> ffn_up_shexp (unedited, jakeatx bytes): s is fitted by per-row LS from dequant(jakeatx up)/BF16 (not exact). Standard error of the fit, from residual/sqrt(K=2048): ~0.04-0.07% relative per row (layers 8/14/20/33 checked), vs quantization noise ~2%. So the product up*down is gauge-consistent to ~0.05% per channel: negligible, no partner spliced. EXTRA list in the script is empty.
 - attn_output, ffn_down_exps: not gauge-coupled.
 - Header/KV, token_embd, output.weight: identical to stock (output.weight stays jakeatx's).
Caveat: the 0.05% is an estimate (true s is unknown); the splice KL will show if it matters (expected ~ runtime-LoRA 0.0347 plus edit-requantization noise).
