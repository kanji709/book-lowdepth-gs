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


if __name__ == '__main__':
    np.set_printoptions(precision=4, suppress=True, linewidth=140)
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
