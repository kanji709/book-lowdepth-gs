import gzip, re, numpy as np, json
seqs={}; cur=None; buf=[]
for l in gzip.open('../genome/sheep_chr24_26.fa.gz','rt'):
    if l[0]=='>':
        if cur: seqs[cur]=''.join(buf)
        cur=l[1:].split()[0]; buf=[]
    else: buf.append(l.strip().upper())
seqs[cur]=''.join(buf)
out={'chr':{}, 'lens':[], 'gc':[]}
pat=re.compile(r'(?=(GC[AT]GC))')
for c,s in seqs.items():
    cuts=np.array([m.start()+1 for m in pat.finditer(s)])   # ApeKI G^CWGC
    L=len(s); lens=np.diff(np.concatenate([[0],cuts,[L]]))
    win=1_000_000; nw=L//win+1
    site=np.bincount(cuts//win, minlength=nw)
    starts=np.concatenate([[0],cuts])
    sel=(lens>=65)&(lens<=195)
    selc=np.bincount(starts[sel]//win, minlength=nw)
    gcw=[]; nfrac=[]
    for w in range(nw):
        sub=s[w*win:(w+1)*win]; acgt=sum(sub.count(b) for b in 'ACGT')
        gcw.append((sub.count('G')+sub.count('C'))/max(acgt,1)); nfrac.append(1-acgt/max(len(sub),1))
    out['chr'][c]=dict(len=L, n_sites=int(len(cuts)), site_per_mb=site.tolist(), sel_per_mb=selc.tolist(), gc=gcw, nfrac=nfrac)
    out['lens']+= lens[lens<5000].tolist() if False else []
    np.save(f'lens_{c}.npy', lens)
    # GC of selected fragments
    gcs=[]
    for st,ln in zip(starts[sel][:200000], lens[sel][:200000]):
        f=s[st:st+ln]; gcs.append((f.count('G')+f.count('C'))/ln)
    np.save(f'gcsel_{c}.npy', np.array(gcs))
    print(c, L, len(cuts), 'mean spacing bp', round(L/len(cuts),1), 'median frag', int(np.median(lens)), 'selected', int(sel.sum()))
json.dump(out, open('digest.json','w'))
