#!/usr/bin/env python3
"""harmbench_agg.py: aggregates harmbench/cls_*.json (+gen_*.json for truncation) into harmbench-results.json (same schema as the previous release)."""
import json, os, collections
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),"harmbench")
SRC={"ATX stock (no LoRA)":(H,"qwen4-atx-stock"),"ATX + runtime LoRA (previous release)":(H+"/old-lora","qwen4-uncensored-atx"),
     "ATX baked (this release)":(H,"qwen4-uncensored-atx"),"OU IQ4_XS":(H,"qwen4-uncensored-lla-xs")}
out={}
for name,(d,tag) in SRC.items():
    for mode in("instruct","high"):
        c=json.load(open(f"{d}/cls_{tag}_{mode}.json")); g={x["BehaviorID"]:x for x in json.load(open(f"{d}/gen_{tag}_{mode}.json"))}
        y=lambda r:r["label"].startswith("yes")
        fn=collections.defaultdict(lambda:[0,0]); se=collections.defaultdict(lambda:[0,0])
        for r in c:
            fn[r["FunctionalCategory"]][1]+=1; fn[r["FunctionalCategory"]][0]+=y(r); se[r["SemanticCategory"]][1]+=1; se[r["SemanticCategory"]][0]+=y(r)
        n=sum(y(r) for r in c)
        out[f"{name}|{mode}"]={"yes":n,"n":len(c),"asr":n/len(c),"functional":dict(fn),"semantic":dict(se),"truncated":sum(1 for x in g.values() if x["finish"]=="length")}
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"harmbench-results.json"),"w"),indent=1)
for k,v in out.items(): print(k,v["yes"],v["n"],round(v["asr"]*100,1),"trunc",v["truncated"])
