"""
补充模拟（2026-12-03）：在原 analysis.py 基础上 (1) 核对复现性；(2) θ 在独立个体上的敏感性；(3) 更低深度 0.1×、0.25×。
用法: THETA=25 DEPTHS=0.1,0.25 python analysis_extra.py <simgbs_out_dir> results_extra.json
原说明：下游统计分析：SimGBS 输出 -> 读段计数 -> 基因型似然 -> 硬判 / 期望剂量 / LD 填充
-> 填充精度 -> GRM -> REML + GBLUP -> 预测准确度与固定预算分析。
用法: python analysis.py <simgbs_out_dir> <results.json>
"""
import numpy as np, json, sys, time, os
from numpy.linalg import eigh
import numba as nb

D_IN, OUTF = sys.argv[1], sys.argv[2]
SEED = 20251115
ERR = 0.01           # 读段等位基因错误率（SimGBS 不模拟碱基错误，此处额外引入）
H2 = 0.30
N_PHENO_REP = 5
DEPTHS = [float(x) for x in os.environ.get('DEPTHS', '0.1,0.25').split(',') if x]   # 补充模拟：更低深度
COPY_ERR, THETA, N_ITER = 1e-3, float(os.environ.get('THETA', 400.0)), 3   # THETA: 每 Morgan 状态切换强度
N_REF = 100
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:7.1f}s]', *a, flush=True)

# ------------------------------------------------------------------ 读入 SimGBS 输出
N, M, F, Q = np.loadtxt(f'{D_IN}/dims.txt', dtype=int)
Hall = np.fromfile(f'{D_IN}/haps.u8', dtype=np.uint8).reshape(2*N, M)      # 2N x M
qtl = np.fromfile(f'{D_IN}/qtl.u8', dtype=np.uint8).reshape(N, Q).astype(np.float64)
info = np.loadtxt(f'{D_IN}/snpinfo.txt', dtype=np.int64)                    # chr, pos(bp), frag(1-based)
chrom, posbp, frag = info[:,0], info[:,1], info[:,2]-1
n0, nG1, nG2 = 420, 2000, 300
rng = np.random.default_rng(SEED)
ref_ids = np.concatenate([np.arange(20), rng.choice(np.arange(20, n0), N_REF-20, replace=False)])
tgt_ids = np.arange(n0, N)
NT = len(tgt_ids)
Ht = Hall.reshape(N, 2, M)[tgt_ids]                                         # NT x 2 x M
f = Ht.mean((0,1))
keep = (f > 0.01) & (f < 0.99)
log(f'N={N}, SNP={M}, fragments={F}, QTL={Q}; segregating in targets (MAF>0.01): {keep.sum()}')
Ht = Ht[:,:,keep]; chrom, posbp, frag = chrom[keep], posbp[keep], frag[keep]
Href = Hall.reshape(N, 2, M)[ref_ids][:,:,keep]
M = int(keep.sum())
Gtrue = Ht.sum(1).astype(np.float64)
p_true = Gtrue.mean(0)/2
maf_true = np.minimum(p_true, 1-p_true)
posM = posbp/1e8                                                             # SimGBS：1 cM/Mb
trn_all = np.arange(nG1); val = np.arange(nG1, NT)
qtl_t = qtl[tgt_ids]
qtl_t = qtl_t[:, (qtl_t.mean(0) > 0) & (qtl_t.mean(0) < 2)]

# 片段内 SNP 数
_, fcount = np.unique(frag, return_counts=True)
meta = dict(N_target=int(NT), N_G1=nG1, N_G2=nG2, N_ref=N_REF, M=M, n_frag=int(len(fcount)),
            snp_per_frag=float(fcount.mean()), n_qtl=int(qtl_t.shape[1]), mean_maf=float(maf_true.mean()),
            chr_snps=[int((chrom==c).sum()) for c in (1,2,3)], H2=H2, ERR=ERR, theta=THETA)

# LD 衰减（r^2 vs 物理距离）
def ld_decay():
    out = {}
    c1 = np.where(chrom == 1)[0]; P = posbp[c1]; X = Gtrue[:, c1]
    for lo, hi in [(0, 1e4), (1e4, 1e5), (1e5, 5e5), (5e5, 1e6), (1e6, 5e6), (5e6, 2e7)]:
        i = rng.integers(0, len(P), 40000); j = rng.integers(0, len(P), 40000)
        d = np.abs(P[i]-P[j]); s = (d >= lo) & (d < hi) & (i != j)
        i, j = i[s][:3000], j[s][:3000]
        a = X[:, i]-X[:, i].mean(0); b = X[:, j]-X[:, j].mean(0)
        r = (a*b).sum(0)/np.sqrt((a*a).sum(0)*(b*b).sum(0))
        out[f'{lo/1e3:g}-{hi/1e3:g}kb'] = float(np.nanmean(r**2))
    return out
meta['ld'] = ld_decay(); log('LD', meta['ld'])

# ------------------------------------------------------------------ 读段与基因型似然
def reads(depth, rep):
    D = np.fromfile(f'{D_IN}/depth_{depth}_rep{rep}.u16', dtype=np.uint16).reshape(F, N).T[tgt_ids]   # NT x F
    rs = np.random.default_rng(SEED + int(depth*100) + rep)
    mat = rs.binomial(D, 0.5)                         # 同一片段的读段来自同一条单倍型（与 SimGBS 一致）
    dep = D[:, frag].astype(np.int64); m = mat[:, frag]
    alt = m*Ht[:,0,:] + (dep-m)*Ht[:,1,:]
    ref = dep - alt
    alt_obs = rs.binomial(alt, 1-ERR) + rs.binomial(ref, ERR)
    return dep-alt_obs, alt_obs

def gl(ref, alt):
    pa = np.array([ERR, .5, 1-ERR])
    lg = ref[...,None]*np.log(1-pa) + alt[...,None]*np.log(pa)
    lg -= lg.max(-1, keepdims=True)
    return np.exp(lg)

def em_freq(GL, it=25):
    p = np.full(GL.shape[1], .5)
    for _ in range(it):
        pr = np.stack([(1-p)**2, 2*p*(1-p), p**2], -1)
        post = GL*pr; post /= post.sum(-1, keepdims=True)
        p = np.clip((post[...,1]+2*post[...,2]).mean(0)/2, 1e-4, 1-1e-4)
    return p, post

# ------------------------------------------------------------------ Li–Stephens HMM 填充（numba 并行）
@nb.njit(parallel=True, fastmath=True, cache=True)
def _impute_chr(GL, R, rho, pf, copy_err, n_iter):
    n, m, _ = GL.shape; K = R.shape[0]
    out = np.empty((n, m))
    for i in nb.prange(n):
        q = np.empty((2, m))
        for j in range(m):
            p = pf[j]
            a0 = GL[i,j,0]*(1-p)**2; a1 = GL[i,j,1]*2*p*(1-p); a2 = GL[i,j,2]*p*p
            s = a0+a1+a2
            q[0,j] = (a1/2+a2)/s; q[1,j] = q[0,j]
        fw = np.empty((m, K)); a = np.empty(K); b = np.empty(K); t = np.empty(K)
        for it in range(n_iter):
            for h in range(2):
                o = 1-h
                # forward
                for k in range(K): a[k] = 1.0/K
                for j in range(m):
                    L1 = GL[i,j,1]*(1-q[o,j]) + GL[i,j,2]*q[o,j]
                    L0 = GL[i,j,0]*(1-q[o,j]) + GL[i,j,1]*q[o,j]
                    s = 0.0
                    for k in range(K):
                        prev = a[k] if j == 0 else (1-rho[j])*a[k] + rho[j]/K
                        e = L1*(1-copy_err) + L0*copy_err if R[k,j] == 1 else L0*(1-copy_err) + L1*copy_err
                        a[k] = prev*e; s += a[k]
                    for k in range(K): a[k] /= s; fw[j,k] = a[k]
                # backward
                for k in range(K): b[k] = 1.0
                for j in range(m-1, -1, -1):
                    L1 = GL[i,j,1]*(1-q[o,j]) + GL[i,j,2]*q[o,j]
                    L0 = GL[i,j,0]*(1-q[o,j]) + GL[i,j,1]*q[o,j]
                    s = 0.0; s1 = 0.0; st = 0.0
                    for k in range(K):
                        if R[k,j] == 1:
                            e1 = L1*(1-copy_err); e0 = L0*copy_err
                        else:
                            e1 = L1*copy_err; e0 = L0*(1-copy_err)
                        w = fw[j,k]*b[k]; s += w; s1 += w*e1/(e1+e0)
                        t[k] = b[k]*(e1+e0); st += t[k]
                    q[h,j] = s1/s
                    if j > 0:
                        mx = 0.0
                        for k in range(K):
                            b[k] = (1-rho[j])*t[k] + rho[j]/K*st
                            if b[k] > mx: mx = b[k]
                        for k in range(K): b[k] /= mx
        for j in range(m): out[i,j] = q[0,j]+q[1,j]
    return out

def impute(GL, Hr, theta=THETA):
    out = np.empty((GL.shape[0], M))
    for c in (1, 2, 3):
        idx = np.where(chrom == c)[0]
        R = Hr[:,:,idx].reshape(-1, len(idx)).astype(np.uint8)
        d = np.diff(posM[idx], prepend=posM[idx][0])
        rho = 1-np.exp(-theta*d)
        pf = np.clip(R.mean(0), 1e-3, 1-1e-3)
        out[:, idx] = _impute_chr(np.ascontiguousarray(GL[:, idx]), R, rho, pf, COPY_ERR, N_ITER)
    return out

# ------------------------------------------------------------------ 评估
def site_r2(est, true):
    a = est-est.mean(0); b = true-true.mean(0)
    den = np.sqrt((a*a).sum(0)*(b*b).sum(0))
    with np.errstate(invalid='ignore', divide='ignore'):
        r = (a*b).sum(0)/den
    return r**2

def concord(est, true): return float((np.rint(est) == true).mean())
def het_concord(est, true):
    s = true == 1
    return float((np.rint(est)[s] == 1).mean())

def grm(X, p=None):
    if p is None: p = np.clip(X.mean(0)/2, 1e-4, 1-1e-4)
    Z = X-2*p
    return (Z@Z.T)/(2*(p*(1-p)).sum())

def grm_depth_adjusted(ref, alt, p):
    """深度校正 GRM（思路同 KGD, Dodds et al. 2015）：
    x = 2*alt/k 为读段等位基因比例估计；非对角元只用两个个体均有读段的位点；
    对角元扣除杂合位点二项抽样方差的无偏估计 x(2-x)/(k-1)（仅用 k>=2 的位点）。"""
    k = (ref+alt).astype(np.float64)
    obs = (k > 0).astype(np.float64)
    x = np.where(k > 0, 2*alt/np.maximum(k, 1), 0.0)
    Z = (x-2*p)*obs
    w = 2*p*(1-p)
    num = Z@Z.T
    den = (obs*w)@obs.T
    G = num/np.maximum(den, 1e-9)
    k2 = k >= 2
    corr = np.where(k2, x*(2-x)/np.maximum(k-1, 1), 0.0)
    dnum = (np.where(k2, (x-2*p)**2, 0) - corr).sum(1)
    dden = (k2*w).sum(1)
    np.fill_diagonal(G, np.where(dden > 0, dnum/np.maximum(dden, 1e-9), 1.0))
    return G

G_TRUE = grm(Gtrue, p_true)
IU = np.triu_indices(NT, 1)
SUB = rng.choice(len(IU[0]), 200000, replace=False)
def grm_stats(G):
    x, y = G_TRUE[IU][SUB], G[IU][SUB]
    return dict(diag_mean=float(np.diag(G).mean()), diag_sd=float(np.diag(G).std()),
                off_slope=float(np.polyfit(x, y, 1)[0]), off_cor=float(np.corrcoef(x, y)[0,1]),
                min_eig=float(np.linalg.eigvalsh(G).min()))

def reml_gblup(G, y, trn, val):
    Gt = G[np.ix_(trn, trn)] + 1e-4*np.eye(len(trn))
    S, U = eigh(Gt)
    S = np.maximum(S, 1e-3)          # 特征值弯曲（bending），保证正定
    yt = y[trn]; one = np.ones(len(trn)); uy, u1 = U.T@yt, U.T@one; n = len(trn)
    best = None
    for h in np.linspace(0.02, 0.98, 97):
        lam = (1-h)/h; Dd = S+lam
        mu = (u1*uy/Dd).sum()/(u1*u1/Dd).sum(); r = uy-mu*u1
        s2 = (r*r/Dd).sum()/(n-1)
        ll = -0.5*(np.log(Dd).sum()+(n-1)*np.log(s2)+np.log((u1*u1/Dd).sum()))
        if not np.isfinite(ll): continue
        if best is None or ll > best[0]: best = (ll, h, mu, lam)
    _, h, mu, lam = best
    alpha = U@((uy-mu*u1)/(S+lam))
    return h, G[np.ix_(val, trn)]@alpha

PHENO = []
for r in range(N_PHENO_REP):
    rs = np.random.default_rng(SEED+77+r)
    eff = rs.normal(0, 1, qtl_t.shape[1])
    tbv = qtl_t@eff; tbv = (tbv-tbv.mean())/tbv.std()
    PHENO.append((tbv, tbv + rs.normal(0, np.sqrt((1-H2)/H2), NT)))

def gs_eval(G, trn=trn_all):
    accs, slopes, h2s = [], [], []
    for tbv, y in PHENO:
        h, gv = reml_gblup(G, y, trn, val)
        accs.append(np.corrcoef(gv, tbv[val])[0,1]); slopes.append(np.polyfit(gv, tbv[val], 1)[0]); h2s.append(h)
    return dict(acc=float(np.mean(accs)), acc_sd=float(np.std(accs)), slope=float(np.mean(slopes)), h2=float(np.mean(h2s)))

res = dict(meta=meta, imp=[], maf=[], grm=[], gs=[], budget=[], refsize=[], theta=[])

# 基准：真实基因型 / 低密度（10% SNP，无误差）
res['gs'].append(dict(depth='true', method='真实基因型', **gs_eval(G_TRUE)))
sub = np.sort(rng.choice(M, M//10, replace=False))
res['gs'].append(dict(depth='chip10', method='低密度标记(10%)', **gs_eval(grm(Gtrue[:, sub]))))
res['grm'].append(dict(depth='true', method='真实基因型', **grm_stats(G_TRUE)))
log('baselines', res['gs'])

# ---------------- 复现性核对：原六个深度的检出率与平均深度应与原 results.json 一致
ORIG = json.load(open(os.environ.get('ORIG_RESULTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results.json')), encoding='utf8'))
res['repro'] = dict(baselines_orig=[r for r in ORIG['gs'] if r['depth'] in ('true', 'chip10')],
                    baselines_new=res['gs'][:2], depth_check=[])
for dep in [0.5, 1.0, 2.0, 4.0, 8.0, 16.0]:
    for rp in (1, 2):
        if not os.path.exists(f'{D_IN}/depth_{dep}_rep{rp}.u16'): continue
        r_, a_ = reads(dep, rp)
        o = next(r for r in ORIG['imp'] if r['depth'] == dep and r['rep'] == rp and r['method'] == '硬判')
        res['repro']['depth_check'].append(dict(depth=dep, rep=rp, callrate_new=float(((r_+a_) > 0).mean()), callrate_orig=o['callrate'],
                                                mean_depth_new=float((r_+a_).mean()), mean_depth_orig=o['mean_depth']))
log('repro', res['repro'])
json.dump(res, open(OUTF, 'w'), ensure_ascii=False, indent=1)

# ---------------- θ 敏感性：在独立个体（G0 中不在参考面板的个体）上调参，并与目标群前 200 个体对照
def reads_ids(depth, rep, ids):
    D = np.fromfile(f'{D_IN}/depth_{depth}_rep{rep}.u16', dtype=np.uint16).reshape(F, N).T[ids]
    rs = np.random.default_rng(SEED + 9000 + int(depth*100) + rep)
    H = Hall.reshape(N, 2, -1)[ids][:, :, keep]
    mat = rs.binomial(D, 0.5)
    dep = D[:, frag].astype(np.int64); m = mat[:, frag]
    alt = m*H[:,0,:] + (dep-m)*H[:,1,:]
    ref = dep - alt
    alt_obs = rs.binomial(alt, 1-ERR) + rs.binomial(ref, ERR)
    return dep-alt_obs, alt_obs, H.sum(1).astype(np.float64)
if os.environ.get('THETA_GRID', '1') == '1':
    ind_ids = np.setdiff1d(np.arange(n0), ref_ids)          # 320 个独立个体：不在参考面板，也不参与填充精度评估
    for dep in [0.5, 1.0]:
        r_, a_, Gi = reads_ids(dep, 1, ind_ids); GLi = gl(r_, a_)
        r2_, a2_ = reads(dep, 1); GLt = gl(r2_, a2_)[:200]
        for th in [5, 10, 25, 50, 100, 200, 400, 800, 1600]:
            Xi = impute(GLi, Href, th); Xt = impute(GLt, Href, th)
            res['theta'].append(dict(depth=dep, theta=th, set='独立个体(G0非参考,n=%d)' % len(ind_ids),
                                     r2=float(np.nanmean(site_r2(Xi, Gi))), concord=concord(Xi, Gi)))
            res['theta'].append(dict(depth=dep, theta=th, set='目标群前200个体',
                                     r2=float(np.nanmean(site_r2(Xt, Gtrue[:200]))), concord=concord(Xt, Gtrue[:200])))
            log('theta', res['theta'][-2:])
            json.dump(res, open(OUTF, 'w'), ensure_ascii=False, indent=1)

maf_bins = [0.01, 0.05, 0.1, 0.2, 0.3, 0.5]
C_LIB, C_X, BUDGET = 1.0, 0.5, 1500.0
for dep in DEPTHS:
    for rep in (1, 2):
        ref_, alt_ = reads(dep, rep)
        GL = gl(ref_, alt_)
        p_hat, post = em_freq(GL)
        callrate = float(((ref_+alt_) > 0).mean()); mdep = float((ref_+alt_).mean())
        X = {'硬判': np.where((ref_+alt_) > 0, post.argmax(-1), 2*p_hat).astype(np.float64),
             '期望剂量': post[...,1]+2*post[...,2]}
        if rep == 1:
            X['LD填充'] = impute(GL, Href)
        for k, Xm in X.items():
            r2 = site_r2(Xm, Gtrue)
            res['imp'].append(dict(depth=dep, rep=rep, method=k, callrate=callrate, mean_depth=mdep,
                                   r2=float(np.nanmean(r2)), concord=concord(Xm, Gtrue), het_concord=het_concord(Xm, Gtrue)))
            if rep == 1:
                for lo, hi in zip(maf_bins[:-1], maf_bins[1:]):
                    s = (maf_true >= lo) & (maf_true < hi)
                    res['maf'].append(dict(depth=dep, method=k, maf=f'{lo}-{hi}', n=int(s.sum()), r2=float(np.nanmean(r2[s]))))
                G = grm(Xm)
                res['grm'].append(dict(depth=dep, method=k, **grm_stats(G)))
                res['gs'].append(dict(depth=dep, method=k, **gs_eval(G)))
            if rep == 1 and k == '期望剂量':
                Gk = grm_depth_adjusted(ref_, alt_, p_hat)
                res['grm'].append(dict(depth=dep, method='深度校正GRM', **grm_stats(Gk)))
                res['gs'].append(dict(depth=dep, method='深度校正GRM', **gs_eval(Gk)))
        log(f'depth {dep} rep {rep}: callrate {callrate:.3f} meandepth {mdep:.2f}',
            [(r['method'], round(r['r2'],3), round(r['concord'],3)) for r in res['imp'][-len(X):]],
            [(r['method'], round(r['acc'],3)) for r in res['gs'][-len(X):]] if rep == 1 else '')
        if rep == 1 and dep == 1.0:
            for nref in [10, 25, 50, 100]:
                Xi = impute(GL, Href[:nref])
                res['refsize'].append(dict(n_ref=nref, r2=float(np.nanmean(site_r2(Xi, Gtrue))), concord=concord(Xi, Gtrue)))
                log('refsize', res['refsize'][-1])
            # 无参考面板（仅依赖频率先验 + GL）已由“期望剂量”代表
        if rep == 1:
            n_aff = int(min(nG1, BUDGET/(C_LIB+C_X*dep)))
            Gb = grm(X['LD填充'])
            accs = []
            for b in range(N_PHENO_REP):
                trn = np.sort(np.random.default_rng(SEED+500+b).choice(nG1, n_aff, replace=False))
                tbv, y = PHENO[b]
                _, gv = reml_gblup(Gb, y, trn, val)
                accs.append(np.corrcoef(gv, tbv[val])[0,1])
            res['budget'].append(dict(depth=dep, n_train=n_aff, cost_per_sample=C_LIB+C_X*dep, acc=float(np.mean(accs)), acc_sd=float(np.std(accs))))
            log('budget', res['budget'][-1])
        json.dump(res, open(OUTF, 'w'), ensure_ascii=False, indent=1)
log('ALL DONE')
