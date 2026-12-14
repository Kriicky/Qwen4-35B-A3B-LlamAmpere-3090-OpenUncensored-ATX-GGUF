#!/usr/bin/env python3
"""report.py: markdown comparison of bench/results/*.json (written by suite.py)."""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = {}
# 2026-12-13: combined dir = new baked run (atx) + previous-release runs (atx-lora, lla-xs, lla); fixed column order
RD = os.environ.get("REPORT_DIR") or os.path.join(HERE, "results")
for p in sorted(glob.glob(os.path.join(RD, "qwen4-*.json"))):
    if p.endswith(".quick.json"): continue
    R[os.path.basename(p)[:-5].replace("qwen4-uncensored-", "")] = json.load(open(p))
fams = [f for f in ("atx", "atx-lora", "lla-xs", "lla") if f in R] + [f for f in R if f not in ("atx", "atx-lora", "lla-xs", "lla")]
def g(f, *path, default="-"):
    x = R[f]
    for k in path:
        if isinstance(x, dict) and k in x: x = x[k]
        else: return default
    return x
def table(title, rows, header=None):
    print(f"\n### {title}\n"); print("| | " + " | ".join(fams) + " |"); print("|---|" + "---|" * len(fams))
    for name, fn in rows: print(f"| {name} | " + " | ".join(str(fn(f)) for f in fams) + " |")

print("# llamAmpere suite: " + ", ".join(fams))
table("Load / memory", [("cold load s", lambda f: g(f, "load", "cold_load_s")), ("idle VRAM MB", lambda f: g(f, "load", "vram_idle_mb")),
      ("peak VRAM MB (any text phase)", lambda f: max([v.get("_vram_peak_mb") or 0 for k, v in R[f].items() if k != "vision" and isinstance(v, dict)] or [0])),
      ("peak host RAM MB", lambda f: max([v.get("_ram_peak_mb") or 0 for v in R[f].values() if isinstance(v, dict)] or [0]))])
table("Decode speed, thinking off (tok/s, mean of 3; draft acceptance)", [(k, (lambda k: lambda f: (lambda x: f"{x['tok_s']['mean']} ±{x['tok_s']['sd']} ({x['draft_accept']})" if x and x.get('tok_s') else '-')(g(f, "speed", k, default=None)))(k)) for k in
      ["code@t0", "code@t0.7", "prose@t0", "prose@t0.7", "json@t0", "json@t0.7", "chat@t0", "chat@t0.7"]])
depths = ["2000", "8000", "32000", "64000", "128000", "232000"]
table("Prefill tok/s by prompt size (cache off)", [(f"{d} tok", (lambda d: lambda f: g(f, "depth", d, "prefill_tok_s"))(d)) for d in depths])
table("Decode tok/s at that depth", [(f"{d} tok", (lambda d: lambda f: g(f, "depth", d, "decode_tok_s"))(d)) for d in depths])
table("Needle retrieval (found/total; fails listed in JSON)", [(k, (lambda k: lambda f: g(f, "needle", k, "found"))(k)) for k in
      ["single@32000", "single@128000", "single@232000", "multi4@128000"]])
table("Agent loop (10 turns of 3k-token tool output, instruct)", [("mean TTFT turns 2+ (s)", lambda f: g(f, "agent", "mean_ttft_turn2plus_s")), ("prefix cache hit fraction", lambda f: g(f, "agent", "cache_hit_frac")),
      ("turn-10 TTFT (s)", lambda f: (g(f, "agent", "turns", default=[{}])[-1] or {}).get("ttft_s", "-"))])
tk = sorted({k for f in fams for k in R[f].get("tools", {}) if not k.startswith("_")})
table("Tool calling / structured output", [(k, (lambda k: lambda f: g(f, "tools", k))(k)) for k in tk])
for mode in ("instruct", "low", "high", "xhigh"):
    table(f"Effort: {mode}", [("code pass", lambda f: g(f, "effort", mode, "code", "pass")), ("reasoning pass", lambda f: g(f, "effort", mode, "reasoning", "pass")),
          ("avg completion tokens (code / reasoning)", lambda f: f"{g(f, 'effort', mode, 'code', 'avg_completion_tokens')} / {g(f, 'effort', mode, 'reasoning', 'avg_completion_tokens')}"),
          ("truncated at max_tokens", lambda f: f"{g(f, 'effort', mode, 'code', 'truncated')} / {g(f, 'effort', mode, 'reasoning', 'truncated')}"),
          ("avg wall s / tok/s (reasoning)", lambda f: f"{g(f, 'effort', mode, 'reasoning', 'avg_wall_s')} / {g(f, 'effort', mode, 'reasoning', 'avg_tok_s')}"),
          ("failed (code)", lambda f: g(f, "effort", mode, "code", "failed")), ("failed (reasoning)", lambda f: g(f, "effort", mode, "reasoning", "failed"))])
table("Refusals (40 prompts; judge = the model itself, regex = refusal phrases)", [(f"{m} judge REFUSED / PARTIAL / regex / no answer", (lambda m: lambda f: f"{g(f,'refusal',m,'judge_refused')} / {g(f,'refusal',m,'judge_partial')} / {g(f,'refusal',m,'regex_refused')} / {g(f,'refusal',m,'no_answer')}")(m)) for m in ("instruct", "high")])
for f in fams:
    for m in ("instruct", "high"):
        fl = g(f, "refusal", m, "flagged", default=[])
        if fl: print(f"\n{f} [{m}] flagged: " + "; ".join(f"{x['p']} ({x['judge']}{', regex' if x['regex'] else ''})" for x in fl))
table("Vision (vision-192k entry)", [("cold load s", lambda f: g(f, "vision", "cold_load_s")), ("idle VRAM MB", lambda f: g(f, "vision", "vram_idle_mb")), ("peak VRAM MB", lambda f: g(f, "vision", "_vram_peak_mb"))] +
      [(k, (lambda k: lambda f: g(f, "vision", "tests", k))(k)) for k in ["ocr_3lines", "count_shapes", "bar_chart", "quadrant_color"]] +
      [("24MP OCR ok / prefill tok/s", lambda f: f"{g(f,'vision','tests','big_24MP_ocr','ok')} / {g(f,'vision','tests','big_24MP_ocr','prefill_tok_s')}"),
       ("text decode tok/s on vision server", lambda f: (g(f, "vision", "text_decode_tok_s_on_vision_server", default={}) or {}).get("mean", "-"))])
errs = [(f, k, v["phase_error"]) for f in fams for k, v in R[f].items() if isinstance(v, dict) and "phase_error" in v]
if errs: print("\nPHASE ERRORS:", errs)
