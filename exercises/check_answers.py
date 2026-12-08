"""习题参考答案中全部数值的计算与核对。python3 exercises/check_answers.py [章号 ...]
习题与答案.md 中的数字必须与本脚本输出一致。只用 模拟案例_SimGBS/results.json、extra/results_extra.json（5.10）与闭式公式。"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
res = json.load(open(os.path.join(HERE, '..', '模拟案例_SimGBS', 'results.json')))


def post(nA, na, p, eps):
    """读到 nA 条 A、na 条 a；p 为 A 的频率；错误碱基概率 eps/3；HWE 先验。返回 (AA, Aa, aa) 后验。"""
    lik = np.array([(1 - eps) ** nA * (eps / 3) ** na, 0.5 ** (nA + na), (eps / 3) ** nA * (1 - eps) ** na])
    pri = np.array([p * p, 2 * p * (1 - p), (1 - p) ** 2])
    u = lik * pri
    return lik, pri, u, u / u.sum()


def imp(depth, method, key):
    v = [x[key] for x in res['imp'] if float(x['depth']) == depth and x['method'] == method]
    return float(np.mean(v))


def ch2():
    print('== 第二章 ==')
    d = 2.0
    p0 = math.exp(-d); p1 = d * math.exp(-d)
    print(f'2.2 d=2: P(0)={p0:.4f} P(1)={p1:.4f} P(>=1)={1 - p0:.4f} P(>=3)={1 - math.exp(-d) * (1 + d + d * d / 2):.4f}')
    print('2.3 Q=20 ->', 10 ** (-20 / 10), ' Q=30 ->', 10 ** (-30 / 10), ' Q=13 ->', round(10 ** (-1.3), 4),
          ' e=0.002 -> Q=', round(-10 * math.log10(0.002), 2))
    lik, pri, u, po = post(1, 0, 0.3, 0.01)
    print('2.4 (A), p=0.3, eps=0.01: lik', lik.round(6), 'prior', pri.round(2), 'unnorm', u.round(6), 'sum', round(u.sum(), 6), 'post', po.round(4))
    lik, pri, u, po = post(2, 0, 0.5, 0.001)
    print('2.5 (A,A), p=0.5, eps=0.001: lik', lik.round(6), 'prior', pri.round(2), 'unnorm', u.round(6), 'sum', round(u.sum(), 6), 'post', po.round(4))
    d = 3.0
    a = math.exp(-d); b = 2 * (math.exp(-d / 2) - math.exp(-d))
    print(f'2.9 d=3: none={a:.4f} one-allele={b:.4f} total={a + b:.4f}')
    rng = np.random.default_rng(1)
    k = rng.poisson(3.0, 2_000_000); a = rng.binomial(k, 0.5)
    print('2.9 Monte Carlo (seed 1, 2e6 sites):', round(float(((k == 0) | (a == 0) | (a == k)).mean()), 4))
    c = [(x['mean_depth'], x['callrate']) for x in res['imp'] if x['method'] == '硬判' and x['depth'] == 1.0][0]
    print(f'2.8 1x: mean_depth={c[0]:.3f} callrate={c[1]:.3f} poisson={1 - math.exp(-c[0]):.3f}')
    for dd in (0.5, 1.0, 2.0, 4.0, 8.0, 16.0):
        cr = np.mean([x['callrate'] for x in res['imp'] if x['method'] == '硬判' and x['depth'] == dd])
        print(f'   depth {dd}: callrate={cr:.3f} poisson(1-e^-d)={1 - math.exp(-dd):.3f}')


def ch3():
    print('== 第三章 ==')
    print('3.5 p=0.3 HWE prior', [round(0.3 ** 2, 2), round(2 * 0.3 * 0.7, 2), round(0.7 ** 2, 2)])
    lik, pri, u, po = post(0, 1, 0.3, 0.01)
    print('3.5 (a), p(A)=0.3, eps=0.01: lik', lik.round(6), 'unnorm', u.round(6), 'sum', round(u.sum(), 6), 'post', po.round(4),
          'dose(a)=', round(po[1] + 2 * po[2], 4))
    lik, pri, u, po = post(2, 1, 0.5, 0.001)
    print('3.6 (A,A,a), p=0.5, eps=0.001: lik', lik.round(8), 'unnorm', u.round(8), 'post', po.round(5), 'dose(a)=', round(po[1] + 2 * po[2], 4))
    print('3.7 观测检出率与泊松：')
    for dd in (0.5, 1.0, 4.0):
        md = np.mean([x['mean_depth'] for x in res['imp'] if x['method'] == '硬判' and x['depth'] == dd])
        cr = imp(dd, '硬判', 'callrate')
        print(f'   {dd}x: mean_depth={md:.3f} poisson={1 - math.exp(-md):.3f} observed={cr:.3f} ratio={cr / (1 - math.exp(-md)):.3f}')
    print('3.8 各深度 r2（期望剂量 / HMM 填充）及差值：')
    for dd in (0.5, 1.0, 2.0, 4.0, 8.0, 16.0):
        a, b = imp(dd, '期望剂量', 'r2'), imp(dd, 'LD填充', 'r2')
        print(f'   {dd}x: dose={a:.3f} hmm={b:.3f} diff={b - a:.3f}; concord dose={imp(dd, "期望剂量", "concord"):.3f}')
    print('3.9 参考面板规模 r2：')
    prev = None
    for x in res['refsize']:
        print(f"   n_ref={x['n_ref']}: r2={x['r2']:.3f}", '' if prev is None else f'gain={x["r2"] - prev:.3f}')
        prev = x['r2']
    print('   meta ld:', {k: round(v, 3) for k, v in res['meta']['ld'].items()})


def ch4():
    print('== 第四章 ==')
    X = np.array([[0, 1, 2], [1, 1, 0], [2, 0, 1]], float); pf = np.array([0.5, 0.4, 0.5])
    Z = (X - 2 * pf) / np.sqrt(2 * pf * (1 - pf)); G = Z @ Z.T / X.shape[1]
    print('4.5 2p', 2 * pf, 'sd', np.sqrt(2 * pf * (1 - pf)).round(4))
    print('4.5 Z\n', Z.round(4)); print('4.5 G\n', G.round(4))
    Gm = np.array([[1, 1.2], [1.2, 1]]); lam = 0.2
    Gl = (1 - lam) * Gm + lam * np.eye(2)
    print('4.7 eig before', np.linalg.eigvalsh(Gm).round(3), 'after', np.linalg.eigvalsh(Gl).round(3), 'Glam', Gl.round(3).tolist())
    print('4.6/4.8 期望剂量 GRM：c, c^2, 对角元均值, 非对角元回归系数, diag/c, slope/c^2')
    for r in res['grm']:
        if r['method'] == '期望剂量':
            d = float(r['depth']); c = imp(d, '硬判', 'callrate')
            print(f"   {d}x: c={c:.3f} c2={c * c:.4f} diag={r['diag_mean']:.3f} slope={r['off_slope']:.4f} diag/c={r['diag_mean'] / c:.3f} slope/c2={r['off_slope'] / c ** 2:.3f}")
    import sys as _s
    _s.path.insert(0, os.path.join(HERE, '..', 'figures'))
    import worked_examples as w
    r = w.d2()
    print('4.9 Gd[1,1]=%.3f  Gk[0,0]=%.3f  Gk[0,1]=%.3f' % (r['Gd'][1, 1], r['Gk'][0, 0], r['Gk'][0, 1]))
    # 4.11（2026-12-04 新增，对应表 4.6）：期望剂量 GRM 压缩 ≈ 剂量 r²、(r²)²
    g = {(float(x['depth']), x['method']): x for x in res['grm'] if x['depth'] != 'true'}
    r2 = [x['r2'] for x in res['imp'] if float(x['depth']) == 1.0 and x['method'] == '期望剂量' and x['rep'] == 1][0]
    dg, sl = g[(1.0, '期望剂量')]['diag_mean'], g[(1.0, '期望剂量')]['off_slope']
    print('4.11 (a) r2=%.3f diag=%.3f slope=%.4f  diag/r2=%.2f (rounded %.2f)  r2^2=%.4f  slope/r2^2=%.2f (rounded %.2f)'
          % (r2, dg, sl, dg / r2, round(dg, 3) / round(r2, 3), r2 ** 2, sl / r2 ** 2, round(sl, 4) / round(round(r2, 3) ** 2, 4)))
    h = [x['r2'] for x in res['imp'] if float(x['depth']) == 0.5 and x['method'] == 'LD填充' and x['rep'] == 1][0]
    print('4.11 (c) HMM 0.5x r2=%.3f r2^2=%.3f slope=%.3f' % (h, h * h, g[(0.5, 'LD填充')]['off_slope']))


def ch5():
    print('== 第五章 ==')
    i, sa, L = 2.0, 10.0, 2.0
    rt = next(x['acc'] for x in res['gs'] if x['depth'] == 'true')
    rd = next(x['acc'] for x in res['gs'] if str(x['depth']) == '1.0' and x['method'] == '期望剂量')
    rh = next(x['acc'] for x in res['gs'] if str(x['depth']) == '1.0' and x['method'] == 'LD填充')
    print(f'5.5 r_true={rt:.3f} r_dose1x={rd:.3f}  R_true={i * rt * sa / L:.2f} R_dose={i * rd * sa / L:.2f} diff={i * (rt - rd) * sa / L:.2f} ratio={rd / rt:.3f}')
    for d in (1.0, 3.0, 10.0):
        c = 1 + 0.5 * d
        print(f'5.6 budget 2400 d={d}: C={c:.2f} n={math.floor(2400 / c)}')
    for c in (0.1, 0.5):
        sg = 0.3 / c; print(f'5.7 c={c}: sigma_g2={sg:.2f} h2={sg / (sg + 0.7):.4f}')
    h = math.sqrt(0.3)
    print(f'5.8 sqrt(0.3)={h:.4f}; 0.45/sqrt(0.3)={0.45 / h:.4f}; dose1x r*sqrt(h2)={rd * h:.4f} hmm1x={rh * h:.4f} true={rt * h:.4f}')
    b = res['budget']
    print('5.9 budget acc:', [(x['depth'], x['n_train'], round(x['acc'], 3), round(x['acc_sd'], 3)) for x in b])
    print(f"   best-worst={b[0]['acc'] - b[-1]['acc']:.3f}  0.5x-1x={b[0]['acc'] - b[1]['acc']:.4f} sd(0.5x)={b[0]['acc_sd']:.3f} sd(1x)={b[1]['acc_sd']:.3f}")
    ex = json.load(open(os.path.join(HERE, '..', '模拟案例_SimGBS', 'extra', 'results_extra.json')))
    for d in (0.1, 0.25):
        r2 = np.mean([x['r2'] for x in ex['imp'] if float(x['depth']) == d and x['method'] == 'LD填充'])
        bb = next(x for x in ex['budget'] if float(x['depth']) == d)
        print(f"5.10 (补充模拟 results_extra.json) {d}x: hmm r2={r2:.3f} n_train={bb['n_train']} acc={bb['acc']:.3f}±{bb['acc_sd']:.3f}")


def ch1():
    print('== 第一章 ==')
    for d in (0.1, 0.25, 0.5, 1, 2, 4):
        print(f'1.5/1.7 d={d}: P(0)=e^-d={math.exp(-d):.4f} covered={1 - math.exp(-d):.4f}')
    for d in (0.5, 1.0):
        c = imp(d, '硬判', 'callrate')
        print(f'1.6 {d}x: sim callrate={c:.4f} missing={1 - c:.4f}; poisson missing={math.exp(-d):.4f}')


def ch6():
    print('== 第六章 ==')
    for d in (0.5, 4.0):
        c = 1 + 0.5 * d
        print(f'6.5 budget 3000 d={d}: C={c:.2f} n={math.floor(3000 / c)}')
    print('6.5 ratio', math.floor(3000 / 1.25) / math.floor(3000 / 3.0))
    t = next(x['acc'] for x in res['gs'] if x['depth'] == 'true')
    print('6.7 acc/true by depth: 期望剂量 | HMM')
    for d in (0.5, 1.0, 2.0, 4.0, 8.0, 16.0):
        a = next(x['acc'] for x in res['gs'] if str(x['depth']) == str(d) and x['method'] == '期望剂量')
        b = next(x['acc'] for x in res['gs'] if str(x['depth']) == str(d) and x['method'] == 'LD填充')
        print(f'   {d}x: dose={a / t:.3f} hmm={b / t:.3f}')


def chA2():
    """附录二习题 A2.1（A 矩阵）与 A2.2（3 个体 MME），复用 figures/worked_examples.py。"""
    print('== 附录二 ==')
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'figures'))
    import worked_examples as w
    A = w.amat([(0, 0), (0, 0), (1, 2), (3, 2)])
    print('A2.1 A =\n', A, '\n  F =', np.diag(A) - 1)
    r = w.b4(K=w.amat([(0, 0), (0, 0), (1, 2)]), y={1: 5.0, 2: 3.0, 3: 4.6}, h2=0.5)
    print('A2.2 lambda =', r['lam'], '\n  A^-1 =\n', r['Kinv'], '\n  LHS =\n', r['C'], '\n  RHS =', r['rhs'])
    print('  mu =', round(r['mu'], 4), ' u =', np.round(r['u'], 4), ' r2 =', np.round(r['rel'], 4))


if __name__ == '__main__':
    np.set_printoptions(precision=6, suppress=True)
    which = sys.argv[1:] or ['1', '2', '3', '4', '5', '6', 'A2']
    for w in which:
        globals()['ch' + w]()
