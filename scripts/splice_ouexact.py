#!/usr/bin/env python3
"""Build candidates/ou-exact-splice/model.gguf = jakeatx stock ATX file with ONLY the OU-edited tensors' bytes taken from candidates/ou-exact/model.gguf.
Spec: SPLICE = tensors blk.{8..33}.{ffn_down_exps, ffn_down_shexp, ssm_out|attn_output}.weight (78) + EXTRA (coupled partners; empty, see README).
Both files have byte-identical headers/tensor tables (checked), so this is a pure same-offset byte overwrite. Host stdlib python only.
usage: splice_ouexact.py build | verify"""
import sys, os, re, shutil, hashlib, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gguf_tab as G
STOCK = "/Docker/llama-swap/models/qwen4-atx/Qwen4-35B-A3B-ATX-24GB-4.6bpw.gguf"   # READ-ONLY, only read
OUX = "/Docker/llama-swap/ablation/candidates/ou-exact/model.gguf"
D = "/Docker/llama-swap/ablation/candidates/ou-exact-splice"; OUT = D + "/model.gguf"
EXTRA = []   # coupled partners also taken from ou-exact (none needed: ssm_norm is byte-identical in both, shexp scale error ~0.04%)
def is_spliced(n):
    m = re.match(r"blk\.(\d+)\.(ffn_down_exps|ffn_down_shexp|ssm_out|attn_output)\.weight$", n)
    return (bool(m) and 8 <= int(m.group(1)) <= 33) or n in EXTRA
def load():
    A = G.parse(STOCK); B = G.parse(OUX)
    assert A["m"][:A["data"]] == B["m"][:B["data"]], "headers/tensor tables differ"
    return A, B
def sel(A): return [t for t in A["ts"] if is_spliced(t["name"])]
def build():
    assert not os.path.exists(OUT), OUT + " exists"
    A, B = load(); S = sel(A); assert len(S) == 78 + len(EXTRA), len(S)
    free = shutil.disk_usage("/Docker").free; assert free - A["n"] > 40e9, f"free {free/1e9:.0f} GB too low"
    os.makedirs(D, exist_ok=True); tmp = OUT + ".partial"
    with open(STOCK, "rb") as s, open(tmp, "wb") as o: shutil.copyfileobj(s, o, 64 << 20)
    with open(tmp, "r+b") as o:
        for t in S:
            lo = A["data"] + t["off"]; o.seek(lo); o.write(B["m"][lo:lo + t["size"]])
    os.rename(tmp, OUT); json.dump(dict(spliced=[t["name"] for t in S]), open(D + "/splice_spec.json", "w"), indent=1)
    print("built", OUT, len(S), "tensors")
def verify():
    A, B = load(); C = G.parse(OUT); S = {t["name"] for t in sel(A)}; ok = True
    assert A["n"] == C["n"]; assert A["m"][:A["data"]] == C["m"][:C["data"]], "header differs"
    print("header+tensor table byte-identical to stock:", True)
    h = lambda X, t: hashlib.sha1(X["m"][X["data"] + t["off"]:X["data"] + t["off"] + t["size"]]).hexdigest()
    nS = nU = 0
    for ta, tb, tc in zip(A["ts"], B["ts"], C["ts"]):
        assert ta["name"] == tc["name"] and (ta["dims"], ta["type"], ta["off"], ta["size"]) == (tc["dims"], tc["type"], tc["off"], tc["size"])
        if ta["name"] in S:
            if h(C, tc) != h(B, tb): ok = False; print("MISMATCH vs ou-exact", ta["name"])
            if h(C, tc) == h(A, ta): ok = False; print("spliced tensor equals stock?!", ta["name"])
            nS += 1
        else:
            if h(C, tc) != h(A, ta): ok = False; print("MISMATCH vs stock", ta["name"])
            nU += 1
    print(f"tensors {nS+nU}: {nS} byte-identical to ou-exact (spliced), {nU} byte-identical to jakeatx stock; ALL OK={ok}"); sys.exit(0 if ok else 1)
{"build": build, "verify": verify}[sys.argv[1]]()
