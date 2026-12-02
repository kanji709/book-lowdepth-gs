"""书中算例的数值计算（D2–D4）。python3 figures/worked_examples.py d2|d3|d4 。只用 results.json 与闭式公式。"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(HERE, '..', '模拟案例_SimGBS', 'results.json')))

# ---------------- D2：3 个体 × 4 SNP 的 GRM 玩具算例（示例数据） ----------------
P_ALT = np.array([0.4, 0.5, 0.3, 0.6])            # 替代等位基因 a 的频率（示例数据，视为已知）
# (a_ij, k_ij)：替代等位基因读段数 / 总读段数
READS = [[(0, 3), (1, 2), (1, 2), (0, 0)],
         [(2, 2), (0, 0), (0, 2), (3, 3)],
         [(0, 2), (2, 3), (0, 0), (1, 2)]]
EPS = 0.001


def posterior_dose(a, k, p, eps=EPS):
    """各基因型（0,1,2 个 a）的后验概率与期望剂量；错误碱基概率 eps/3，HWE 先验。"""
    if k == 0:
        return np.array([(1 - p) ** 2, 2 * p * (1 - p), p * p])
    r = k - a   # 参考等位基因读段数
    lik = np.array([(1 - eps) ** r * (eps / 3) ** a, 0.5 ** k, (eps / 3) ** r * (1 - eps) ** a])
    post = lik * np.array([(1 - p) ** 2, 2 * p * (1 - p), p * p])
    return post / post.sum()


def d2():
    n, m = len(READS), len(P_ALT)
    hard = np.zeros((n, m)); dose = np.zeros((n, m)); x = np.full((n, m), np.nan); k_ = np.zeros((n, m), int)
    for i in range(n):
        for j in range(m):
            a, k = READS[i][j]; k_[i, j] = k
            post = posterior_dose(a, k, P_ALT[j])
            hard[i, j] = 2 * P_ALT[j] if k == 0 else float(np.argmax(post))   # 无读段：以 2p 代入（中心化后为 0）
            dose[i, j] = post @ np.array([0, 1, 2])
            if k > 0:
                x[i, j] = 2 * a / k
    den = np.sum(2 * P_ALT * (1 - P_ALT))
    Gh = (hard - 2 * P_ALT) @ (hard - 2 * P_ALT).T / den
    Gd = (dose - 2 * P_ALT) @ (dose - 2 * P_ALT).T / den
    Gk = np.zeros((n, n))
    for i in range(n):
        for l in range(n):
            if i != l:
                js = [j for j in range(m) if k_[i, j] > 0 and k_[l, j] > 0]
                num = sum((x[i, j] - 2 * P_ALT[j]) * (x[l, j] - 2 * P_ALT[j]) for j in js)
                Gk[i, l] = num / sum(2 * P_ALT[j] * (1 - P_ALT[j]) for j in js)
            else:
                js = [j for j in range(m) if k_[i, j] >= 2]
                num = sum((x[i, j] - 2 * P_ALT[j]) ** 2 - x[i, j] * (2 - x[i, j]) / (k_[i, j] - 1) for j in js)
                Gk[i, l] = num / sum(2 * P_ALT[j] * (1 - P_ALT[j]) for j in js)
    return dict(hard=hard, dose=dose, Gh=Gh, Gd=Gd, Gk=Gk, den=den, x=x, k=k_)


# ---------------- D3：选择响应算例（i、σ_A、L 为假设值） ----------------
I_ASSUMED, SIGMA_A_ASSUMED, L_ASSUMED = 1.755, 1.0, 3.0   # 假设：选最优 10%（正态下 i≈1.755）；σ_A 取 1；L = 3 年


def d3():
    def acc(depth, method):
        return next(x['acc'] for x in res['gs'] if str(x['depth']) == str(depth) and x['method'] == method)
    rows = [('真实基因型', acc('true', '真实基因型')), ('1× 期望剂量（无 LD）', acc(1.0, '期望剂量')),
            ('1× 参考单倍型 HMM 填充', acc(1.0, 'LD填充'))]
    out = []
    for nm, r in rows:
        Rg = I_ASSUMED * r * SIGMA_A_ASSUMED
        out.append((nm, r, Rg, Rg / L_ASSUMED, r / rows[0][1]))
    return out


# ---------------- 附录二（数量遗传学与统计基础）算例：均为示例数据 ----------------
def b1(p=0.6, a=1.0, d=0.5):
    """单位点：平均效应、育种值、显性离差与方差组分。p 为 A1 频率，基因型值 +a、d、−a。"""
    q = 1 - p
    M = a * (p - q) + 2 * p * q * d
    alpha = a + d * (q - p)
    freq = np.array([p * p, 2 * p * q, q * q])
    gval = np.array([a, d, -a])
    bv = np.array([2 * q * alpha, (q - p) * alpha, -2 * p * alpha])
    dom = gval - M - bv
    return dict(M=M, alpha=alpha, bv=bv, dom=dom, VA=2 * p * q * alpha ** 2, VD=(2 * p * q * d) ** 2,
                check_VA=float(freq @ bv ** 2), check_mean_bv=float(freq @ bv), check_VD=float(freq @ dom ** 2))


PED = [(0, 0), (0, 0), (1, 2), (1, 3)]  # 个体 1–4 的（父, 母），0 = 未知（示例系谱）


def amat(ped=PED):
    """表格法（递推）计算加性关系矩阵 A。"""
    n = len(ped)
    A = np.zeros((n, n))
    for i in range(n):
        s, d = ped[i]
        for j in range(i):
            v = 0.0
            if s: v += 0.5 * A[j, s - 1]
            if d: v += 0.5 * A[j, d - 1]
            A[i, j] = A[j, i] = v
        A[i, i] = 1 + (0.5 * A[s - 1, d - 1] if s and d else 0)
    return A


Y_B4 = {2: 2.8, 3: 4.1, 4: 4.6}  # 个体 2、3、4 的表型（示例数据），个体 1 无记录
H2_B4 = 0.3


def b4(K=None, y=Y_B4, h2=H2_B4):
    """一个固定效应（总均值）的动物模型 MME：y = 1μ + Zu + e，Var(u)=Kσ²_A，λ=σ²_e/σ²_A。"""
    K = amat() if K is None else K
    n = K.shape[0]
    ids = sorted(y)
    yv = np.array([y[i] for i in ids])
    X = np.ones((len(ids), 1))
    Z = np.zeros((len(ids), n))
    for r, i in enumerate(ids):
        Z[r, i - 1] = 1
    lam = (1 - h2) / h2
    Kinv = np.linalg.inv(K)
    C = np.block([[X.T @ X, X.T @ Z], [Z.T @ X, Z.T @ Z + lam * Kinv]])
    rhs = np.concatenate([X.T @ yv, Z.T @ yv])
    sol = np.linalg.solve(C, rhs)
    Cinv = np.linalg.inv(C)
    pev_over_s2e = np.diag(Cinv)[1:]          # PEV = C^{uu} σ²_e
    rel = 1 - pev_over_s2e * lam / np.diag(K)  # r² = 1 − PEV/(K_ii σ²_A)
    return dict(lam=lam, Kinv=Kinv, C=C, rhs=rhs, mu=sol[0], u=sol[1:], rel=rel)


# ---------------- W1：第五章 GBLUP 小算例（示例数据） ----------------
G_W1 = np.array([[1.00, 0.45, 0.20, 0.50], [0.45, 1.05, 0.15, 0.40],
                 [0.20, 0.15, 0.95, 0.10], [0.50, 0.40, 0.10, 1.00]])
Y_W1 = {1: 4.2, 2: 3.6, 3: 2.8}  # 个体 4 无表型


def w1(G=G_W1):
    r = b4(K=G, y=Y_W1, h2=0.3)
    u = r['u']
    r['eig'] = np.linalg.eigvalsh(G)
    r['u4_regression'] = float(G[3, :3] @ np.linalg.solve(G[:3, :3], u[:3]))
    Gs = G * 0.5 + np.diag(np.diag(G)) * 0.5  # 非对角元减半（示意 GRM 压缩）
    r['u_offdiag_half'] = b4(K=Gs, y=Y_W1, h2=0.3)['u']
    return r


# ---------------- W3：第三章 2×2 单倍型表的 LD（示例数据） ----------------
HAP_W3 = {'A1B1': 90, 'A1B2': 10, 'A2B1': 20, 'A2B2': 80}  # 参考面板 200 条单倍型


def w3(h=HAP_W3):
    n = sum(h.values())
    pA, pB, pAB = (h['A1B1'] + h['A1B2']) / n, (h['A1B1'] + h['A2B1']) / n, h['A1B1'] / n
    D = pAB - pA * pB
    r2 = D ** 2 / (pA * (1 - pA) * pB * (1 - pB))
    Dmax = min(pA * (1 - pB), (1 - pA) * pB) if D > 0 else min(pA * pB, (1 - pA) * (1 - pB))
    pB_A1 = h['A1B1'] / (h['A1B1'] + h['A1B2']); pB_A2 = h['A2B1'] / (h['A2B1'] + h['A2B2'])
    var_expl = pA * (pB_A1 - pB) ** 2 + (1 - pA) * (pB_A2 - pB) ** 2
    return dict(pA=pA, pB=pB, D=D, r2=r2, Dprime=D / Dmax, pB_given_A1=pB_A1, pB_given_A2=pB_A2,
                var_explained_ratio=var_expl / (pB * (1 - pB)))


if __name__ == '__main__':
    np.set_printoptions(precision=4, suppress=True, linewidth=140)
    if sys.argv[1] == 'w3':
        print(w3())
    if sys.argv[1] == 'w1':
        for k, v in w1().items():
            print(k, '\n', v)
    if sys.argv[1] == 'b1':
        for k, v in b1().items():
            print(k, v)
    if sys.argv[1] == 'b3':
        print('A =\n', amat()); print('F =', np.diag(amat()) - 1)
    if sys.argv[1] == 'b4':
        for k, v in b4().items():
            print(k, '\n', v)
    if sys.argv[1] == 'd3':
        for o in d3():
            print(o[0], f'r={o[1]:.4f} R/gen={o[2]:.4f} R/yr={o[3]:.4f} ratio={o[4]:.4f}')
    if sys.argv[1] == 'd2':
        r = d2()
        print('分母 Σ2p(1-p) =', r['den'])
        print('硬判基因型\n', r['hard']); print('期望剂量\n', r['dose'])
        print('x=2a/k\n', r['x'])
        for k in ('Gh', 'Gd', 'Gk'):
            print(k, '\n', r[k])
