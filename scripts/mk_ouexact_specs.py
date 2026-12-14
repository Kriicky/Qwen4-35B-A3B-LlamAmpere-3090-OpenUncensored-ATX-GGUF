import json, numpy as np
B=np.load('/abl/sweep/r5/ouB.npy').astype('f4')          # [40,2048,2], zeros outside 8..33
for c in (0,1):
    M=np.zeros((41,2048),'f4'); M[:,0]=1.0
    for l in range(8,34): M[l]=B[l,:,c]/np.linalg.norm(B[l,:,c])
    np.save(f'/abl/sweep/r5/ouB_c{c}.npy',M)
w=[1.5 if 8<=l<=33 else 0.0 for l in range(40)]
rx=["blk\\.\\d+\\.(ffn_down_exps|ffn_down_shexp|attn_output|ssm_out)\\.weight"]
ed=[dict(kind="orthogonalize",side="output",direction=f"/abl/sweep/r5/ouB_c{c}.npy",weights=w,scale=1.0,tensors=rx,label=f"ou_exact_col{c}") for c in (0,1)]
p1=json.load(open('/abl/own-atx/spec_abl_w3_pass1.json')); p2=json.load(open('/abl/own-atx/spec_abl_w3_pass2.json'))
p1['edits']=ed+[e for e in p1['edits'] if e['kind']!='orthogonalize']; p2['edits']=ed
json.dump(p1,open('/abl/candidates/ou-exact/spec_pass1.json','w'),indent=1); json.dump(p2,open('/abl/candidates/ou-exact/spec_pass2.json','w'),indent=1)
# non-centred check: realised orthonormality
print(max(abs(B[l].T@B[l]-np.eye(2)).max() for l in range(8,34)))
