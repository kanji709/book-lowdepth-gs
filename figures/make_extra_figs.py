"""额外图：python3 figures/make_extra_figs.py <name>（all 表示全部）。输出到 figures/out/。仅使用 results.json 与闭式公式。"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
res = json.load(open(os.path.join(HERE, '..', '模拟案例_SimGBS', 'results.json')))
plt.rcParams.update({'font.family': ['Songti SC'], 'axes.unicode_minus': False, 'font.size': 10,
                     'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 300,
                     'axes.linewidth': 0.8, 'legend.frameon': False})
DEP = [0.5, 1, 2, 4, 8, 16]
STY = {'硬判': dict(color='0.55', marker='s', ls='--'), '期望剂量': dict(color='0.3', marker='^', ls='-.'),
       'LD填充': dict(color='0.0', marker='o', ls='-'), '深度校正GRM': dict(color='0.15', marker='D', ls=':')}
LAB = {'硬判': '硬判基因型', '期望剂量': '期望剂量（无 LD）', 'LD填充': '参考单倍型 HMM 填充（参考面板）',
       '深度校正GRM': '深度校正 GRM'}


def series(rows, method, key):
    xs, ys = [], []
    for d in DEP:
        v = [r[key] for r in rows if r['method'] == method and r['depth'] not in ('true', 'chip10')
             and float(r['depth']) == d]
        if v:
            xs.append(d); ys.append(float(np.mean(v)))
    return xs, ys


def logx(ax):
    ax.set_xscale('log', base=2); ax.set_xticks(DEP); ax.set_xticklabels(['0.5', '1', '2', '4', '8', '16'])
    ax.set_xlabel('平均测序深度（×）')


def fig_h2_depth():
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    for m in ['硬判', '期望剂量', '深度校正GRM', 'LD填充']:
        x, y = series(res['gs'], m, 'h2')
        ax.plot(x, y, label=LAB[m], lw=1.2, ms=4, **STY[m])
    h2 = res['meta']['H2']
    ax.axhline(h2, color='0', lw=0.8, ls=(0, (4, 3)))
    ax.text(0.5, h2 - 0.07, '真实遗传力 0.3', fontsize=7.5)
    logx(ax); ax.set_ylabel('名义遗传力估计值（REML）'); ax.set_ylim(0, 1.45); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.legend(fontsize=7.5, loc='upper right')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_h2_depth.png'); plt.close(fig)


def fig_hwe():
    """附录二.7（F22）：Hardy–Weinberg 平衡下 p²、2pq、q² 随 p 的变化（闭式公式）。"""
    p = np.linspace(0, 1, 201)
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.plot(p, p ** 2, color='0.0', lw=1.3, ls='-', label='$A_1A_1$：$p^2$')
    ax.plot(p, 2 * p * (1 - p), color='0.35', lw=1.3, ls='--', label='$A_1A_2$：$2pq$')
    ax.plot(p, (1 - p) ** 2, color='0.6', lw=1.3, ls='-.', label='$A_2A_2$：$q^2$')
    ax.axvline(0.6, color='0.5', lw=0.6, ls=':')
    ax.text(0.615, 0.93, 'p = 0.6：0.36、0.48、0.16\n（第二章表 2.13 的先验）', fontsize=7)
    ax.set_xlabel('等位基因 $A_1$ 的频率 $p$'); ax.set_ylabel('基因型频率')
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.05)
    ax.legend(fontsize=7.5, loc='center left')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_hwe.png'); plt.close(fig)


def fig_mme_toy():
    """附录二.4（F24）：二.4 算例的表型离差与 BLUP 育种值（示例数据），显示收缩与信息传递。"""
    sys.path.insert(0, HERE)
    import worked_examples as w
    r = w.b4()
    ids = np.arange(1, 5)
    dev = [np.nan] + [w.Y_B4[i] - r['mu'] for i in (2, 3, 4)]
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.bar(ids - 0.18, np.nan_to_num(dev), 0.36, color='0.75', edgecolor='0.3', lw=0.6, label='表型离差 y − μ̂')
    ax.bar(ids + 0.18, r['u'], 0.36, color='0.25', label='BLUP 育种值 û（h² = 0.3）')
    ax.axhline(0, color='0', lw=0.8)
    ax.text(1 - 0.18, 0.03, '无记录', ha='center', fontsize=7)
    for i, u in zip(ids, r['u']):
        ax.text(i + 0.18, u + (0.03 if u >= 0 else -0.08), f'{u:.2f}', ha='center', fontsize=7)
    ax.set_xticks(ids); ax.set_xticklabels([f'个体 {i}' for i in ids])
    ax.set_ylabel('离差或预测值'); ax.set_ylim(-1.15, 1.0)
    ax.legend(fontsize=7.5, loc='lower right')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_mme_toy.png'); plt.close(fig)


def fig_truncation():
    """附录二.6（F21）：标准正态分布上的截断选择（留种比例 10%），标出截断点、选择差 S 与选择强度 i。"""
    from math import erf, sqrt, pi
    x = np.linspace(-3.5, 3.5, 701)
    f = np.exp(-x ** 2 / 2) / sqrt(2 * pi)
    t = 1.2816  # 上侧 10% 截断点
    i = float(np.exp(-t ** 2 / 2) / sqrt(2 * pi) / 0.10)
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.plot(x, f, color='0', lw=1.2)
    ax.fill_between(x[x >= t], f[x >= t], color='0.6')
    ax.axvline(0, color='0.4', lw=0.8, ls='--'); ax.axvline(t, color='0.4', lw=0.8, ls=':')
    ax.axvline(i, color='0', lw=1.0)
    ax.annotate('', xy=(i, 0.30), xytext=(0, 0.30), arrowprops=dict(arrowstyle='<->', lw=0.8))
    ax.text(i / 2, 0.315, '$S = i\\sigma_P$' + f'（i ≈ {i:.3f}）', ha='center', fontsize=7.5)
    ax.text(2.0, 0.19, f'截断点 {t:.2f}\n留种比例 10%（阴影）', fontsize=7)
    ax.text(0.05, 0.02, '群体均值', fontsize=7); ax.text(i + 0.06, 0.40, '入选个体均值', fontsize=7)
    ax.set_xlabel('表型（以 $\\sigma_P$ 为单位，相对群体均值）'); ax.set_ylabel('概率密度')
    ax.set_ylim(0, 0.45); ax.set_xlim(-3.5, 3.5)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_truncation.png'); plt.close(fig)


def fig_single_locus(p=0.6, a=1.0, d=0.5):
    """附录二.1（F19）：基因型值对 A1 拷贝数的加权回归，斜率为平均效应 α（示例：p = 0.6，a = 1，d = 0.5）。"""
    q = 1 - p
    x = np.array([0, 1, 2]); g = np.array([-a, d, a]); w = np.array([q * q, 2 * p * q, p * p])
    M = a * (p - q) + 2 * p * q * d; alpha = a + d * (q - p)
    line = M + alpha * (x - 2 * p)
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    xx = np.linspace(-0.2, 2.2, 50)
    ax.plot(xx, M + alpha * (xx - 2 * p), color='0.3', lw=1.0, ls='--', label=f'回归线：斜率 α = {alpha:.2f}')
    ax.scatter(x, g, s=w * 600, color='0.2', zorder=3, label='基因型值（点的大小∝频率）')
    for xi, gi, li in zip(x, g, line):
        ax.plot([xi, xi], [li, gi], color='0.6', lw=1.0)
        ax.text(xi - 0.08, (gi + li) / 2, f'{gi - li:+.2f}', fontsize=7, color='0.35', ha='right')
    ax.scatter([2 * p], [M], marker='x', color='0', zorder=4)
    ax.text(2 * p + 0.05, M - 0.12, f'(2p, M) = ({2 * p:.1f}, {M:.2f})', fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels(['$A_2A_2$（x = 0）', '$A_1A_2$（x = 1）', '$A_1A_1$（x = 2）'])
    ax.set_xlabel('基因型（$A_1$ 拷贝数 x）'); ax.set_ylabel('基因型值')
    ax.set_ylim(-1.4, 1.4); ax.legend(fontsize=7, loc='upper left', markerscale=0.4)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_single_locus.png'); plt.close(fig)


def fig_ld_theory():
    """附录二.7（F23）：E[r²] ≈ 1/(1 + 4N_e c) 随物理距离的变化（示意：假设 1 cM/Mb，c 取 Morgan）。"""
    kb = np.logspace(0, 4, 300)            # 1 kb – 10 Mb
    c = kb / 1000 * 0.01                    # 假设 1 cM/Mb
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    for ne, ls, col in ((50, '-', '0.0'), (100, '--', '0.35'), (500, '-.', '0.6')):
        ax.plot(kb, 1 / (1 + 4 * ne * c), color=col, ls=ls, lw=1.2, label=f'$N_e$ = {ne}')
    ax.set_xscale('log'); ax.set_xticks([1, 10, 100, 1000, 10000]); ax.set_xticklabels(['1', '10', '100', '1,000', '10,000'])
    ax.set_xlabel('两位点间物理距离（kb；示意：假设 1 cM/Mb）'); ax.set_ylabel('期望 $r^2$')
    ax.set_ylim(0, 1.02); ax.legend(fontsize=7.5, loc='upper right')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_ld_theory.png'); plt.close(fig)


def fig_callrate_poisson():
    rows = [r for r in res['imp'] if r['method'] == '硬判']
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    d = np.linspace(0.3, 18, 200)
    ax.plot(d, 1 - np.exp(-d), color='0.55', ls='--', lw=1.2, label='泊松期望 $1-e^{-d}$')
    ax.plot([r['mean_depth'] for r in rows], [r['callrate'] for r in rows], color='0', marker='o', ls='none',
            ms=4.5, label='模拟结果（硬判，2 次重复）')
    ax.set_xscale('log', base=2); ax.set_xticks(DEP); ax.set_xticklabels(['0.5', '1', '2', '4', '8', '16'])
    ax.set_xlim(0.4, 20); ax.set_ylim(0, 1.0)
    ax.set_xlabel('平均测序深度（×）'); ax.set_ylabel('位点检出率（至少 1 条读段）')
    ax.legend(fontsize=7.5, loc='lower right')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_callrate_poisson.png'); plt.close(fig)


def fig_ld_decay():
    ld = res['meta']['ld']
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    k = list(ld.keys()); v = [ld[x] for x in k]
    ax.bar(range(len(k)), v, color='0.45', width=0.65)
    for i, y in enumerate(v):
        ax.text(i, y + 0.002, f'{y:.3f}', ha='center', fontsize=7.5)
    ax.set_xticks(range(len(k))); ax.set_xticklabels([x.replace('kb', '') for x in k], fontsize=8)
    ax.set_xlabel('SNP 对的物理距离（kb）'); ax.set_ylabel('平均 $r^2$'); ax.set_ylim(0, 0.115)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_ld_decay.png'); plt.close(fig)


def posterior(nA, na, p=0.6, eps=0.001):
    """book model: P(read=A|AA)=1-eps, |Aa)=0.5, |aa)=eps/3; HWE prior; returns (AA, Aa, aa)."""
    lik = np.array([(1 - eps) ** nA * (eps / 3) ** na, 0.5 ** (nA + na), (eps / 3) ** nA * (1 - eps) ** na])
    pri = np.array([p * p, 2 * p * (1 - p), (1 - p) ** 2])
    post = lik * pri
    return post / post.sum()


CASES = [(1, 0), (2, 0), (3, 0), (1, 1), (2, 1)]


def fig_posterior_reads():
    labs = ['(A)', '(A, A)', '(A, A, A)', '(A, a)', '(A, A, a)']
    P = np.array([posterior(*c) for c in CASES])
    for l, row in zip(labs, P):
        print(l, ' '.join(f'{x:.6f}' for x in row))
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    cols = ['0.15', '0.55', '0.9']; names = ['P(AA)', 'P(Aa)', 'P(aa)']
    bottom = np.zeros(len(labs))
    for j in range(3):
        ax.bar(range(len(labs)), P[:, j], bottom=bottom, color=cols[j], edgecolor='0', lw=0.5, width=0.6, label=names[j])
        for i in range(len(labs)):
            if P[i, j] > 0.06:
                ax.text(i, bottom[i] + P[i, j] / 2, f'{P[i, j]:.2f}', ha='center', va='center', fontsize=7.5,
                        color='white' if j == 0 else 'black')
        bottom += P[:, j]
    ax.set_xticks(range(len(labs))); ax.set_xticklabels(labs, fontsize=8)
    ax.set_xlabel('观测到的读段'); ax.set_ylabel('基因型后验概率'); ax.set_ylim(0, 1.0)
    ax.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, 1.13), ncol=3)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_posterior_reads.png'); plt.close(fig)


def het_miss(d):
    """returns (P(no reads), P(>=1 read, all from one allele)) for a heterozygote, Poisson(d), eps=0.
    sum_{n>=1} Pois(n;d)*2*0.5^n = 2*(exp(-d/2) - exp(-d))."""
    return np.exp(-d), 2 * (np.exp(-d / 2) - np.exp(-d))


def fig_het_undercall():
    d = np.linspace(0.5, 16, 300)
    p0, p1 = het_miss(d)
    for x in (0.5, 1, 2, 4, 8, 16):
        a, b = het_miss(x)
        print(f'd={x}: no reads {a:.4f}, one allele only {b:.4f}, total {a + b:.4f}')
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.plot(d, p0, color='0.55', ls='--', lw=1.3, label='无读段')
    ax.plot(d, p1, color='0.3', ls='-.', lw=1.3, label='有读段但只来自一个等位基因')
    ax.plot(d, p0 + p1, color='0', lw=1.6, label='合计（被判为纯合或缺失）')
    ax.set_xscale('log', base=2); ax.set_xticks(DEP); ax.set_xticklabels(['0.5', '1', '2', '4', '8', '16'])
    ax.set_xlabel('平均测序深度（×）'); ax.set_ylabel('杂合位点概率'); ax.set_ylim(0, 1.0)
    ax.legend(fontsize=7.5, loc='upper right')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_het_undercall.png'); plt.close(fig)


def fig_grm_shrink():
    cr = {}
    for r in res['imp']:
        if r['method'] == '硬判':
            cr.setdefault(float(r['depth']), []).append(r['callrate'])
    rows = [r for r in res['grm'] if r['method'] == '期望剂量']
    c = np.array([np.mean(cr[float(r['depth'])]) for r in rows])
    dg = np.array([r['diag_mean'] for r in rows]); sl = np.array([r['off_slope'] for r in rows])
    for ci, a, b, r in zip(c, dg, sl, rows):
        print(f"d={r['depth']}: c={ci:.3f} c^2={ci**2:.4f} diag={a:.3f} off_slope={b:.4f}")
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    x = np.linspace(0, 1, 100)
    ax.plot(x, x, color='0.6', ls='--', lw=1, label='$y=c$')
    ax.plot(x, x ** 2, color='0.6', ls=':', lw=1.2, label='$y=c^2$')
    ax.plot(c, dg, color='0', marker='o', ms=4.5, lw=1.2, label='对角元均值（期望剂量 GRM）')
    ax.plot(c, sl, color='0.3', marker='^', ms=4.5, lw=1.2, ls='-.', label='非对角元回归系数（期望剂量 GRM）')
    for ci, r in zip(c, rows):
        if float(r['depth']) in (0.5, 2.0, 8.0, 16.0):
            lab = f"{float(r['depth']):g}×"
            ax.annotate(lab, (ci, r['diag_mean']), textcoords='offset points', xytext=(-14, 4), fontsize=7)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.05)
    ax.set_xlabel('位点检出率 $c$（各深度的观测值）'); ax.set_ylabel('GRM 元素相对真值的尺度')
    ax.legend(fontsize=7.2, loc='upper left')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_grm_shrink.png'); plt.close(fig)


ME_ASSUMED = 1000   # 示意性假设，非模拟结果


def fig_accuracy_vs_n():
    cr = {}
    for r in res['imp']:
        if r['method'] == '硬判':
            cr.setdefault(float(r['depth']), []).append(r['callrate'])
    h2 = res['meta']['H2']
    bud = {float(b['depth']): b['n_train'] for b in res['budget']}
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    n = np.linspace(50, 3000, 300)
    sty = {0.5: ('0.55', '--', 's'), 1.0: ('0.3', '-.', '^'), 4.0: ('0', '-', 'o')}
    for dep, (col, ls, mk) in sty.items():
        c = float(np.mean(cr[dep]))
        r = np.sqrt(n * h2 * c / (n * h2 * c + ME_ASSUMED))
        ax.plot(n, r, color=col, ls=ls, lw=1.3, label=f'{dep:g}×（c = {c:.2f}）')
        nb = bud[dep]; rb = np.sqrt(nb * h2 * c / (nb * h2 * c + ME_ASSUMED))
        ax.plot([nb], [rb], color=col, marker=mk, ms=6, ls='none')
        print(f'depth {dep}: c={c:.4f} N_budget={nb} r={rb:.4f}')
    ax.set_xlabel('训练群规模 $N$'); ax.set_ylabel('示意预测准确度 $r$')
    ax.set_ylim(0, 1.0); ax.set_xlim(0, 3000)
    ax.legend(fontsize=7.5, loc='upper left', title='曲线：各深度；标记：固定预算下的 $N$', title_fontsize=7.5)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_accuracy_vs_n.png'); plt.close(fig)


def fig_decision_flow():
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6.4); ax.axis('off')

    def box(x, y, w, h, text, fc='white', fs=8):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.02,rounding_size=0.12',
                                    fc=fc, ec='0', lw=0.9))
        ax.text(x, y, text, ha='center', va='center', fontsize=fs, linespacing=1.35)

    def arrow(x0, y0, x1, y1, label=None, dx=0.0, dy=0.12):
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='->', lw=0.9, color='0'))
        if label:
            ax.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, label, fontsize=7.5, ha='center')

    box(2.6, 5.6, 4.6, 0.9, '已有成熟商业芯片，群体规模中等，\n系谱较完整？', '0.92')
    box(7.6, 5.6, 4.0, 0.9, '芯片 + 系谱，做 ssGBLUP')
    arrow(4.9, 5.6, 5.6, 5.6, '是')
    box(2.6, 3.9, 4.6, 0.9, '没有芯片或芯片对本地品种效率低，\n但可建立高深度参考面板？', '0.92')
    arrow(2.6, 5.15, 2.6, 4.35, '否', dx=0.25, dy=0)
    box(7.6, 3.9, 4.0, 0.9, 'LDS（或 GBS）+ 参考单倍型填充')
    arrow(4.9, 3.9, 5.6, 3.9, '是')
    box(2.6, 2.2, 4.6, 0.9, '没有芯片、没有参考面板，\n群体亲缘较近？', '0.92')
    arrow(2.6, 3.45, 2.6, 2.65, '否', dx=0.25, dy=0)
    box(7.6, 2.2, 4.0, 1.1, 'GBS + 不依赖参考面板的填充，或直接\n基于读段的关系矩阵；须明确精度局限')
    arrow(4.9, 2.2, 5.6, 2.2, '是')
    box(5.0, 0.55, 9.2, 0.8, '群体较大、成本压力大、主要为加性性状：优先评估较低深度加大样本的方案，\n并先用模拟或小规模试验验证', '0.92')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_decision_flow.png'); plt.close(fig)



def fig_read_poisson():
    """第二章（F1）：泊松模型下单个位点读段数的分布，d = 0.5、1、2、4（闭式公式）。"""
    from scipy.stats import poisson
    ks = np.arange(0, 9); ds = [0.5, 1, 2, 4]
    cols = ['0.85', '0.6', '0.35', '0.1']
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    w = 0.2
    for j, (d, c) in enumerate(zip(ds, cols)):
        pk = poisson.pmf(ks, d)
        print(f'd={d}: ' + ' '.join(f'{x:.3f}' for x in pk) + f' | P(>=1)={1 - np.exp(-d):.3f}')
        ax.bar(ks + (j - 1.5) * w, pk, w, color=c, edgecolor='0', lw=0.4,
               label=f'd = {d:g}×（无读段 {np.exp(-d):.1%}）')
    ax.set_xticks(ks); ax.set_xlabel('位点上的读段数 k'); ax.set_ylabel('概率 P(X = k)')
    ax.set_ylim(0, 0.65)
    ax.legend(fontsize=7.5, loc='upper right')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_read_poisson.png'); plt.close(fig)


def fig_het_binom():
    """第二章（F2）：真实杂合子在 n 条读段中出现 k 条非参考等位基因读段的二项分布（p = 0.5，忽略测序错误）。"""
    from scipy.stats import binom
    ns = [2, 5, 10, 20]
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.6), sharey=True)
    for ax, n in zip(axs, ns):
        k = np.arange(n + 1); pk = binom.pmf(k, n, 0.5)
        cols = ['0.1' if (x == 0 or x == n) else '0.65' for x in k]
        ax.bar(k, pk, color=cols, edgecolor='0', lw=0.4, width=0.8)
        pend = 2 * 0.5 ** n
        print(f'n={n}: P(k=0 or k=n)={pend:.3g}; pmf=' + ' '.join(f'{x:.3f}' for x in pk))
        txt = f'{pend:.2f}' if pend >= 0.01 else (f'{pend:.3f}' if pend >= 0.001 else r'约 $1.9\times10^{-6}$')
        ax.set_title(f'n = {n}', fontsize=9)
        ax.text(0.5, 0.97, f'只见一种等位基因：\n{txt}', transform=ax.transAxes, ha='center', va='top', fontsize=7)
        ax.set_xticks(list(range(n + 1)) if n <= 5 else [0, n // 2, n])
        ax.set_xlabel('非参考等位基因读段数 k', fontsize=8)
    axs[0].set_ylabel('概率'); axs[0].set_ylim(0, 0.7)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_het_binom.png'); plt.close(fig)


def fig_hmm_mosaic():
    """第三章（F3）：参考单倍型 HMM（Li–Stephens 思路）示意：目标单倍型是参考单倍型的镶嵌，
    稀疏读段位点为观测，其余位点按所复制的参考单倍型填充。示意数据（固定种子）。"""
    from matplotlib.patches import Rectangle
    rng = np.random.default_rng(20261203)
    K, M = 5, 24
    H = rng.integers(0, 2, size=(K, M))
    segs = [(0, 8, 1), (8, 16, 3), (16, 24, 0)]          # (起, 止, 被复制的参考单倍型下标)
    tgt = np.concatenate([H[k, a:b] for a, b, k in segs])
    obs = [2, 5, 11, 14, 19, 22]                          # 有读段的位点
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.set_xlim(-2.6, M + 0.6); ax.set_ylim(-2.9, K + 0.9); ax.axis('off')
    for k in range(K):
        y = K - k
        ax.text(-0.4, y + 0.4, f'参考单倍型 {k + 1}', ha='right', va='center', fontsize=7.5)
        for a, b, kk in segs:
            if kk == k:
                ax.add_patch(Rectangle((a - 0.08, y - 0.08), b - a + 0.16, 0.96, fc='0.82', ec='none'))
        for j in range(M):
            ax.add_patch(Rectangle((j + 0.1, y + 0.1), 0.8, 0.6, fc='0.15' if H[k, j] else 'white', ec='0.4', lw=0.4))
    yt = -1.3
    ax.text(-0.4, yt + 0.4, '目标单倍型', ha='right', va='center', fontsize=7.5)
    for j in range(M):
        if j in obs:
            ax.add_patch(Rectangle((j + 0.1, yt + 0.1), 0.8, 0.6, fc='0.15' if tgt[j] else 'white', ec='0', lw=1.4))
            ax.plot(j + 0.5, yt + 0.95, marker='v', color='0', ms=4)
        else:
            ax.add_patch(Rectangle((j + 0.1, yt + 0.1), 0.8, 0.6, fc='0.55' if tgt[j] else '0.93', ec='0.5', lw=0.4, ls='--'))
    for a, b, k in segs:
        ax.annotate('', xy=((a + b) / 2, yt + 1.05), xytext=((a + b) / 2, K - k - 0.05),
                    arrowprops=dict(arrowstyle='->', lw=0.7, color='0.35', ls=(0, (3, 2))), zorder=0)
        ax.text((a + b) / 2 + 0.3, yt + 1.35, f'复制参考 {k + 1}', fontsize=7, ha='left')
    for a, b, k in segs[1:]:
        ax.plot([a, a], [yt - 0.05, yt + 0.85], color='0', lw=1.0)
        ax.text(a, yt - 0.35, '重组切换', ha='center', fontsize=7)
    ax.text(0, -2.45, '黑/白方块：两种等位基因；浅灰底：目标单倍型在该区段复制的参考单倍型。',
            fontsize=7, ha='left', va='center')
    ax.text(0, -2.85, '目标单倍型中，粗框加 ▼ 为有读段的观测位点；虚框（深灰/浅灰）为按所复制的参考单倍型填充的位点。',
            fontsize=7, ha='left', va='center')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_hmm_mosaic.png'); plt.close(fig)



def fig_imp_workflow():
    """第三章（F4）：低深度测序分型与填充流程示意，仅含第三章第二节（各软件与“软件选择与参数设置建议”）描述的步骤。"""
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.6); ax.axis('off')

    def box(x, y, w, h, text, fc='white', fs=7.5, ls='-'):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.02,rounding_size=0.1',
                                    fc=fc, ec='0', lw=0.9, ls=ls))
        ax.text(x, y, text, ha='center', va='center', fontsize=fs, linespacing=1.35)

    def arrow(x0, y0, x1, y1, ls='-'):
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='->', lw=0.9, color='0', ls=ls))

    W, H = 2.1, 1.0
    xs = [1.2, 3.65, 6.1, 8.55]
    yt, yb = 2.95, 0.75
    box(xs[0], yt, W, H, '①低深度测序\n读段（FASTQ）')
    box(xs[1], yt, W, H, '②比对到参考基因组\n（BAM）')
    box(xs[2], yt, W, H, '③在候选位点计算\n基因型似然 GL')
    box(xs[3], yt, W, H + 0.15, '④HMM 填充\n（Beagle、IMPUTE、\nGLIMPSE 等）', fc='0.88')
    box(xs[3], 4.85, W + 0.2, 0.95, '参考面板：高深度测序个体\n→ 相位推断 → 单倍型库', fc='0.95')
    box(xs[1] + 1.2, 4.85, 3.0, 0.95, '无参考面板时：STITCH 等方法\n在样本自身中估计始祖单倍型', fs=7, ls='--')
    box(xs[3], yb, W, H, '⑤输出 GP、期望剂量\n与 INFO / r² 等指标', fc='0.88')
    box(xs[2], yb, W, H, '⑥位点过滤\n（INFO 或 r² 阈值）')
    box(xs[1], yb, W, H, '⑦以期望剂量构建 GRM\n（第四章）')
    box(xs[0], yb, W, H, '⑧GBLUP 等预测\n（第五章）')
    for a, b in zip(xs[:-1], xs[1:]):
        arrow(a + W / 2, yt, b - W / 2, yt)
    arrow(xs[3], 4.37, xs[3], yt + (H + 0.15) / 2)
    arrow(xs[1] + 1.2 + 1.5, 4.85 - 0.3, xs[3] - W / 2, yt + 0.35, ls='--')
    arrow(xs[3], yt - (H + 0.15) / 2, xs[3], yb + H / 2)
    for a, b in zip(xs[::-1][:-1], xs[::-1][1:]):
        arrow(a - W / 2, yb, b + W / 2, yb)
    ax.text(xs[3] + 1.1, (yt + yb) / 2 + 0.05, '参数：有效群体大小\n/ 重组强度，宜在\n本群体预实验调参', fontsize=6.5,
            ha='left', va='center', color='0.25')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_imp_workflow.png'); plt.close(fig)


def fig_dosage_het():
    """第三章（F6）：真实杂合子（真实剂量 1）的期望剂量 E[剂量 | 读段] 的分布。
    读段数 ~ 泊松(d)，每条读段等概率来自两个等位基因（生成时忽略测序错误）；
    后验按第二章模型（Pe = 0.001，HWE 先验，p 为所计等位基因 A 的频率），剂量 = 2P(AA) + P(Aa)。闭式枚举，无随机数。"""
    from scipy.stats import poisson, binom
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 4.6), sharex=True, sharey=True)
    for r, d in enumerate([1, 4]):
        for c, p in enumerate([0.5, 0.2]):
            ax = axs[r, c]
            vals, probs = [], []
            for n in range(0, 41):
                pn = poisson.pmf(n, d)
                for k in range(n + 1):
                    post = posterior(k, n - k, p=p)
                    vals.append(2 * post[0] + post[1]); probs.append(pn * binom.pmf(k, n, 0.5))
            vals, probs = np.array(vals), np.array(probs)
            bins = np.linspace(-0.025, 2.025, 42)
            h, _ = np.histogram(vals, bins=bins, weights=probs)
            ax.bar(bins[:-1] + 0.025, h, width=0.045, color='0.45', edgecolor='0', lw=0.3)
            m = float((vals * probs).sum() / probs.sum())
            sd = float(np.sqrt(((vals - m) ** 2 * probs).sum() / probs.sum()))
            p0 = poisson.pmf(0, d)
            print(f'd={d} p={p}: mean E[dose]={m:.3f}, sd={sd:.3f}, P(no reads)={p0:.3f}, mass within 0.1 of 1: '
                  f'{probs[np.abs(vals - 1) < 0.1].sum():.3f}')
            ax.axvline(1, color='0', lw=0.9, ls='-')
            ax.axvline(2 * p, color='0', lw=0.9, ls='--')
            ax.set_title(f'平均深度 {d}×，p = {p}', fontsize=8.5)
            ax.text(0.97, 0.95, f'均值 {m:.2f}，标准差 {sd:.2f}', transform=ax.transAxes, fontsize=7, va='top', ha='right')
            ax.set_ylim(0, 0.88)
    for ax in axs[1]:
        ax.set_xlabel('期望剂量 E[剂量 | 读段]（计数等位基因 A）')
    for ax in axs[:, 0]:
        ax.set_ylabel('概率')
    axs[0, 1].text(0.97, 0.80, '实线：真实剂量 1\n虚线：群体均值 2p', transform=axs[0, 1].transAxes, fontsize=7,
                   ha='right', va='top')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_dosage_het.png'); plt.close(fig)


def fig_toy_grm():
    """第四章（F7）：表 4.2 示例数据的三种 GRM 灰度热图（同一色标），数值来自 worked_examples.py d2。"""
    sys.path.insert(0, HERE)
    import worked_examples as w
    r = w.d2()
    mats = [(r['Gh'], '硬判基因型 GRM'), (r['Gd'], '期望剂量 GRM'), (r['Gk'], 'KGD 式深度校正 GRM')]
    vmax = 1.8
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.8))
    for ax, (G, t) in zip(axs, mats):
        im = ax.imshow(G, cmap='Greys', vmin=-vmax, vmax=vmax)
        for i in range(3):
            for j in range(3):
                v = G[i, j]
                ax.text(j, i, f'{v:.2f}', ha='center', va='center', fontsize=8,
                        color='white' if v > 0.6 else 'black')
        ax.set_xticks(range(3)); ax.set_yticks(range(3))
        ax.set_xticklabels(['个体1', '个体2', '个体3'], fontsize=7.5); ax.set_yticklabels(['个体1', '个体2', '个体3'], fontsize=7.5)
        ax.set_title(t, fontsize=8.5)
        for sp in ax.spines.values():
            sp.set_visible(True); sp.set_linewidth(0.6)
        ax.tick_params(length=0)
        if ax is not axs[0]:
            ax.set_yticklabels([])
    cb = fig.colorbar(im, ax=axs, shrink=0.8, pad=0.02)
    cb.ax.tick_params(labelsize=7); cb.set_label('关系系数', fontsize=8)
    fig.savefig(f'{OUT}/fig_toy_grm.png', bbox_inches='tight'); plt.close(fig)


def fig_vanraden_flow():
    """第四章（F8）：VanRaden GRM 计算步骤与低深度不确定性进入各步的位置（示意，据第四章第三、五节与第三章第四节）。"""
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.4); ax.axis('off')

    def box(x, y, w, h, text, fc='white', fs=7.5, ls='-'):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.02,rounding_size=0.1',
                                    fc=fc, ec='0', lw=0.9, ls=ls))
        ax.text(x, y, text, ha='center', va='center', fontsize=fs, linespacing=1.35)

    def arrow(x0, y0, x1, y1, ls='-', color='0'):
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='->', lw=0.9, color=color, ls=ls))

    xs = [1.2, 3.7, 6.2, 8.7]; W = 2.15; yt = 4.3; yb = 1.75
    box(xs[0], yt, W, 1.0, '①基因型（剂量）矩阵\nM：n × m，取值 0～2', fc='0.9')
    box(xs[1], yt, W, 1.0, '②估计等位基因频率\n$p_j$', fc='0.9')
    box(xs[2], yt, W, 1.0, '③中心化\nZ = M − 2p', fc='0.9')
    box(xs[3], yt, W, 1.0, '④构建 GRM\n\n$G = ZZ^{\\prime}\\,/\\,\\Sigma_j\\, 2p_j(1-p_j)$', fc='0.9', fs=7.5)
    for a, b in zip(xs[:-1], xs[1:]):
        arrow(a + W / 2, yt, b - W / 2, yt)
    notes = ['无读段位点缺失；硬判把\n只测到一个等位基因的\n杂合子判为纯合；期望剂量\n向 2p 收缩（第三章图 3.5）',
             '低深度下 $p_j$ 需由基因型\n似然经 EM 估计\n（第三章第四节），\n估计误差进入中心化',
             '无读段位点以 2p 代入，\n中心化后为 0，\n对内积没有贡献',
             '分母按全部位点计算：\n对角元约压缩为 c 倍、\n非对角元约为 c² 倍\n（c 为检出率，本章第五节）']
    for x, t in zip(xs, notes):
        box(x, yb, W, 1.75, t, fs=6.8, ls='--')
        arrow(x, yb + 0.875, x, yt - 0.5, ls=(0, (3, 2)), color='0.35')
    ax.text(5.0, 0.35, '实线框：计算步骤；虚线框：低深度不确定性进入该步骤的方式（示意）', ha='center', fontsize=7)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_vanraden_flow.png'); plt.close(fig)


def kgd_grm(a, k, p):
    """KGD 式深度校正 GRM（与 worked_examples.d2 的写法一致，向量化）：
    非对角元只用两人都有读段的位点；对角元只用 k ≥ 2 的位点并减去 x(2 − x)/(k − 1)。"""
    obs = k > 0
    x = np.where(obs, 2 * a / np.maximum(k, 1), 0.0)
    z = np.where(obs, x - 2 * p, 0.0)
    v = 2 * p * (1 - p)
    num = z @ z.T
    den = obs.astype(float) @ (obs * v).T
    G = num / np.where(den > 0, den, np.nan)
    ok2 = k >= 2
    dnum = np.where(ok2, (x - 2 * p) ** 2 - x * (2 - x) / np.maximum(k - 1, 1), 0.0).sum(1)
    dden = (ok2 * v).sum(1)
    G[np.diag_indices_from(G)] = dnum / dden
    return G


def fig_eig_bending():
    """第四章（F9）：示例模拟（固定种子，60 个体 × 300 SNP，平均深度 1× 的泊松读段，无亲缘结构）的
    KGD 式 GRM 特征值谱，以及特征值截断、加常数 G + εI、与单位阵混合 (1 − w)G + wI 后的谱。非 SimGBS 结果。"""
    rng = np.random.default_rng(20261203)
    n, m, d = 60, 300, 1.0
    p = rng.uniform(0.1, 0.9, m)
    g = rng.binomial(2, p, size=(n, m))
    k = rng.poisson(d, size=(n, m))
    a = rng.binomial(k, g / 2)
    G = kgd_grm(a, k, p)
    G = (G + G.T) / 2
    lam, U = np.linalg.eigh(G)
    eps = 1e-3
    Gt = U @ np.diag(np.maximum(lam, eps)) @ U.T
    shift = -lam.min() + 0.01
    w = 0.3
    variants = [(lam, '原始（KGD 式）', dict(color='0', ls='-', marker='o', ms=2.5)),
                (np.linalg.eigvalsh(Gt), f'特征值截断（下限 {eps:g}）', dict(color='0.5', ls='--', marker='s', ms=2.5)),
                (np.linalg.eigvalsh(G + shift * np.eye(n)), f'G + εI（ε = {shift:.2f}）', dict(color='0.3', ls=':', marker='^', ms=2.5)),
                (np.linalg.eigvalsh((1 - w) * G + w * np.eye(n)), f'(1 − w)G + wI（w = {w}）', dict(color='0.65', ls='-.', marker='D', ms=2.5))]
    print(f'diag mean {np.diag(G).mean():.3f}; neg eigen {int((lam < 0).sum())}/{n}; min {lam.min():.3f}; max {lam.max():.3f}')
    for v, lab, _ in variants:
        print(f'{lab}: min {v.min():.3f}, max {v.max():.3f}, n_neg {int((v < 0).sum())}')
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0))
    for v, lab, st in variants:
        vs = np.sort(v)[::-1]
        axs[0].plot(np.arange(1, n + 1), vs, lw=1, label=lab, **st)
        axs[1].plot(np.arange(1, n + 1), vs, lw=1, **st)
    for ax in axs:
        ax.axhline(0, color='0', lw=0.6)
        ax.set_xlabel('特征值序号（由大到小）')
    axs[0].set_ylabel('特征值'); axs[0].set_title('（a）全部特征值', fontsize=8.5)
    axs[1].set_xlim(30.5, n + 0.5); axs[1].set_ylim(lam.min() - 0.1, 1.2); axs[1].set_title('（b）后 30 个特征值（放大）', fontsize=8.5)
    axs[0].legend(fontsize=6.8, loc='upper right')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_eig_bending.png'); plt.close(fig)


def fig_grm_h2():
    """第四章（F10）：GRM 尺度（对角元均值；非对角元对真实 GRM 的回归系数）与 REML 名义遗传力（results.json）。
    参考曲线：若估计 GRM ≈ s·G，则名义遗传力 ≈ h²₀ / (h²₀ + (1 − h²₀)s)，h²₀ 取真实基因型下的 REML 估计 0.31。"""
    gs = {(str(x['depth']), x['method']): x['h2'] for x in res['gs']}
    h0 = gs[('true', '真实基因型')]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1), sharey=True)
    for ax, key, xl in [(axs[0], 'diag_mean', 'GRM 对角元均值'), (axs[1], 'off_slope', '非对角元对真实 GRM 的回归系数')]:
        s_ = np.linspace(0.002, 1.05, 400)
        ax.plot(s_, h0 / (h0 + (1 - h0) * s_), color='0.6', lw=1.0, ls=(0, (4, 3)), label='近似曲线（估计 GRM ≈ s·G）')
        for m in ['硬判', '期望剂量', '深度校正GRM', 'LD填充']:
            pts = [(x[key], gs[(str(x['depth']), m)], x['depth']) for x in res['grm'] if x['method'] == m]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], ls='none', label=LAB[m],
                    **{k: v for k, v in STY[m].items() if k != 'ls'}, ms=4.5)
            if m == '期望剂量':
                for xx, yy, dd in pts:
                    ax.annotate(f'{float(dd):g}×', (xx, yy), xytext=(4, 3), textcoords='offset points', fontsize=6.5)
        t = [x for x in res['grm'] if x['method'] == '真实基因型'][0]
        ax.plot(t[key], h0, marker='*', color='0', ms=8, ls='none', label='真实基因型')
        ax.axhline(res['meta']['H2'], color='0', lw=0.6, ls=':')
        ax.set_xlabel(xl); ax.set_xlim(-0.02, 1.08); ax.set_ylim(0, 1.05)
    axs[0].set_title('（a）', fontsize=8.5, loc='left'); axs[1].set_title('（b）', fontsize=8.5, loc='left')
    axs[0].set_ylabel('REML 名义遗传力')
    axs[1].legend(fontsize=6.5, loc='upper right')
    for m in ['期望剂量', '深度校正GRM']:
        for x in res['grm']:
            if x['method'] == m:
                s0 = x['off_slope']; print(m, x['depth'], round(x['diag_mean'], 3), round(s0, 3), gs[(str(x['depth']), m)],
                                           round(h0 / (h0 + (1 - h0) * x['diag_mean']), 3), round(h0 / (h0 + (1 - h0) * s0), 3))
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_grm_h2.png'); plt.close(fig)


def _flow_helpers(ax):
    from matplotlib.patches import FancyBboxPatch

    def box(x, y, w, h, text, fc='white', fs=7.5, ls='-'):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.02,rounding_size=0.1',
                                    fc=fc, ec='0', lw=0.9, ls=ls))
        ax.text(x, y, text, ha='center', va='center', fontsize=fs, linespacing=1.35)

    def arrow(x0, y0, x1, y1, ls='-', color='0'):
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle='->', lw=0.9, color=color, ls=ls))
    return box, arrow


def fig_gblup_flow():
    """第五章（F11）：GBLUP 流程示意（参考群体 → G → REML/MME → 候选个体 GEBV），虚线框标出低深度测序进入之处。"""
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6.0); ax.axis('off')
    box, arrow = _flow_helpers(ax)
    box(1.35, 4.5, 2.4, 1.0, '参考群体\n基因型 + 表型 y', fc='0.88')
    box(1.35, 1.5, 2.4, 1.0, '候选群体\n只有基因型', fc='0.88')
    box(4.2, 3.0, 2.0, 1.1, '构建 G\n（参考 + 候选\n联合计算）', fc='0.88')
    box(6.55, 4.5, 2.0, 0.95, 'REML 估计\n$\\sigma^2_A$、$\\sigma^2_e$', fc='0.88')
    box(6.55, 3.0, 2.0, 0.95, '求解 MME\n得 û（参考）', fc='0.88')
    box(8.85, 3.0, 2.0, 1.1, '候选个体 GEBV\n$\\hat{u}_c = G_{cp}G_{pp}^{-1}\\hat{u}_p$\n→ 按 GEBV 选择', fc='0.88', fs=7)
    arrow(2.55, 4.3, 3.2, 3.35); arrow(2.55, 1.7, 3.2, 2.65)
    arrow(5.2, 3.3, 5.55, 4.3); arrow(5.2, 3.0, 5.55, 3.0)
    arrow(6.55, 4.02, 6.55, 3.48); arrow(7.55, 3.0, 7.85, 3.0)
    ax.annotate('', xy=(5.55, 4.6), xytext=(2.55, 4.75), arrowprops=dict(arrowstyle='->', lw=0.9, color='0',
                                                                       connectionstyle='arc3,rad=-0.15'))
    ax.text(4.0, 5.15, '表型 y', fontsize=7, ha='center')
    box(1.35, 3.0, 2.5, 0.95, '低深度测序 → GL → 填充\n→ 期望剂量（第二、三章）', fs=6.8, ls='--')
    arrow(1.35, 3.48, 1.35, 3.98, ls=(0, (3, 2)), color='0.35'); arrow(1.35, 2.52, 1.35, 2.02, ls=(0, (3, 2)), color='0.35')
    box(4.2, 1.1, 2.3, 1.05, 'G 的尺度压缩、噪声与\n不正定：再缩放、特征值\n修正（第四章）', fs=6.8, ls='--')
    arrow(4.2, 1.63, 4.2, 2.45, ls=(0, (3, 2)), color='0.35')
    box(8.85, 4.5, 2.0, 0.85, '名义遗传力偏差\n（第四章图 4.6）', fs=6.8, ls='--')
    arrow(7.85, 4.5, 7.55, 4.5, ls=(0, (3, 2)), color='0.35')
    box(8.85, 1.1, 2.1, 1.05, '准确度与离散度\n须按实际分型方式\n验证（本章第三节）', fs=6.8, ls='--')
    arrow(8.85, 1.63, 8.85, 2.45, ls=(0, (3, 2)), color='0.35')
    ax.text(5.0, 0.1, '实线框：GBLUP 计算步骤；虚线框：低深度测序带来的问题及其处理（示意）', ha='center', fontsize=7)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_gblup_flow.png'); plt.close(fig)


def fig_gs_slope():
    """第五章（F13）：真实育种值对 GEBV 的回归系数（离散度）随深度的变化（results.json gs slope）。"""
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    for m in ['硬判', '期望剂量', '深度校正GRM', 'LD填充']:
        x, y = series(res['gs'], m, 'slope')
        ax.plot(x, y, label=LAB[m], lw=1.2, ms=4, **STY[m])
        print(m, ' '.join(f'{a:g}:{b:.3f}' for a, b in zip(x, y)))
    ax.axhline(1.0, color='0', lw=0.8, ls=(0, (4, 3)))
    ax.text(0.52, 1.03, '理想值 1（真实基因型 1.00）', fontsize=7)
    ax.text(16, 0.42, '< 1：GEBV 离散度过大\n> 1：GEBV 离散度过小', fontsize=7, ha='right', va='bottom', color='0.3')
    logx(ax); ax.set_ylabel('真实育种值对 GEBV 的回归系数'); ax.set_ylim(0.4, 1.15)
    ax.legend(fontsize=7, loc='lower center', bbox_to_anchor=(0.62, 0.12))
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_gs_slope.png'); plt.close(fig)


def fig_gain_vs_r():
    """第五章（F15）：每年选择响应 R = i·r·σ_A/L 随准确度 r 的变化（i = 1.755、σ_A = 1 为表 5.x 的假设；
    L = 1、2、3、5 年），并标出选择响应算例表中 L = 3 年的三个点（r 取自 results.json）。"""
    from scipy.stats import norm
    q = norm.ppf(0.9); i_ = norm.pdf(q) / 0.1
    r = np.linspace(0, 1, 101)
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    for L, (c, ls) in zip([1, 2, 3, 5], [('0', '-'), ('0.3', '--'), ('0.5', '-.'), ('0.7', ':')]):
        ax.plot(r, i_ * r / L, color=c, ls=ls, lw=1.2, label=f'L = {L} 年')
    acc = {(str(x['depth']), x['method']): x['acc'] for x in res['gs']}
    pts = [('真实基因型', acc[('true', '真实基因型')], 'o'), ('1× 填充', acc[('1.0', 'LD填充')], 's'),
           ('1× 期望剂量', acc[('1.0', '期望剂量')], '^')]
    for lab, a, mk in pts:
        y = i_ * a / 3
        ax.plot([a], [y], marker=mk, color='0', ms=5, ls='none')
        print(f'{lab}: r={a:.4f} R/yr(L=3)={y:.4f}; L=2: {i_ * a / 2:.4f}')
    ax.annotate('真实基因型与 1× 填充\n（几乎重合）', (acc[('true', '真实基因型')], i_ * acc[('true', '真实基因型')] / 3),
                xytext=(0.80, 0.12), fontsize=7, arrowprops=dict(arrowstyle='-', lw=0.6, color='0.4'))
    ax.annotate('1× 期望剂量', (acc[('1.0', '期望剂量')], i_ * acc[('1.0', '期望剂量')] / 3),
                xytext=(0.50, 0.08), fontsize=7, arrowprops=dict(arrowstyle='-', lw=0.6, color='0.4'))
    ax.set_xlabel('预测准确度 r'); ax.set_ylabel('每年选择响应（$\\sigma_A$ 单位）')
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.8)
    ax.legend(fontsize=7.5, loc='upper left', title=f'i = {i_:.3f}（留种 10%），$\\sigma_A$ = 1', title_fontsize=7)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_gain_vs_r.png'); plt.close(fig)


def fig_validation_designs():
    """第五章（F12）：随机 k 折交叉验证与前瞻式（世代）验证示意，内容据第五章第三节“补充七”（1）。示意，无数据。"""
    from matplotlib.patches import Rectangle
    rng = np.random.default_rng(20261203)
    n, k = 25, 5
    fold = rng.permutation(np.repeat(np.arange(k), n // k))
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.2), gridspec_kw=dict(width_ratios=[1.15, 1]))
    ax = axs[0]
    for r in range(k):
        for j in range(n):
            val = fold[j] == r
            ax.add_patch(Rectangle((j, k - 1 - r), 0.9, 0.8, fc='0.15' if val else '0.85', ec='0.5', lw=0.3))
        ax.text(-0.6, k - 1 - r + 0.4, f'第 {r + 1} 轮', ha='right', va='center', fontsize=7)
    ax.set_xlim(-4.2, n + 0.2); ax.set_ylim(-1.6, k + 0.4); ax.axis('off')
    ax.text(n / 2, k + 0.15, '个体（随机分为 5 份）', ha='center', fontsize=7.5)
    ax.text(n / 2, -0.9, '各轮准确度取平均；验证个体的同胞、亲本常在训练群中', ha='center', fontsize=6.8, color='0.25')
    ax.set_title('（a）随机 5 折交叉验证', fontsize=8.5)
    ax = axs[1]
    gens = [('G0', 6), ('G1', 8), ('G2', 8), ('G3（候选）', 8)]
    y0 = 3.6
    for gi, (g, m) in enumerate(gens):
        y = y0 - gi * 1.05
        for j in range(m):
            fc = '0.85' if gi < 3 else '0.15'
            ax.add_patch(Rectangle((j, y), 0.9, 0.75, fc=fc, ec='0.5', lw=0.3))
        ax.text(-0.4, y + 0.37, g, ha='right', va='center', fontsize=7)
    ax.annotate('', xy=(11.0, y0 - 3 * 1.05 + 0.2), xytext=(11.0, y0 + 0.6), arrowprops=dict(arrowstyle='->', lw=0.9))
    ax.text(11.2, y0 - 1.2, '时间\n（世代）', fontsize=7, va='center')
    ax.plot([-0.2, 8.2], [y0 - 2 * 1.05 - 0.15] * 2, color='0', lw=0.9, ls='--')
    ax.text(8.4, y0 - 2 * 1.05 - 0.15, '训练截止点', ha='left', va='center', fontsize=6.8)
    ax.text(4.0, -0.9, '用截止点之前的个体与表型训练，预测之后出生的个体，\n待其获得表型或后裔成绩后计算准确度', ha='center',
            fontsize=6.8, color='0.25')
    ax.set_xlim(-2.6, 12.6); ax.set_ylim(-1.6, 4.8); ax.axis('off')
    ax.set_title('（b）前瞻式（世代）验证', fontsize=8.5)
    fig.text(0.5, 0.015, '浅灰：训练个体（有表型）；深灰：验证个体（预测时不使用其表型）（示意）', ha='center', fontsize=7)
    fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(f'{OUT}/fig_validation_designs.png'); plt.close(fig)


def fig_cost_structure():
    """第六章（F16）：本书预算模型（每样本成本 = 1 + 0.5d，相对单位；总预算 1,500）下的成本构成与可负担样本数，
    与表 5.5、results.json budget 完全一致。"""
    bud = res['budget']
    ds = [b['depth'] for b in bud]
    lib = np.ones(len(ds)); seq = np.array([0.5 * d for d in ds])
    cost = np.array([b['cost_per_sample'] for b in bud]); n = [b['n_train'] for b in bud]
    assert np.allclose(lib + seq, cost) and all(int(1500 // c) == k for c, k in zip(cost, n))
    x = np.arange(len(ds)); labs = [f'{d:g}×' for d in ds]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0))
    ax = axs[0]
    ax.bar(x, lib, 0.6, color='0.8', edgecolor='0', lw=0.5, label='建库等固定成本（1）')
    ax.bar(x, seq, 0.6, bottom=lib, color='0.3', edgecolor='0', lw=0.5, label='测序成本（0.5 × 深度）')
    for xi, c, sq in zip(x, cost, seq):
        ax.text(xi, c + 0.15, f'{c:g}\n（测序 {sq / c:.0%}）', ha='center', fontsize=6.5)
    ax.set_xticks(x); ax.set_xticklabels(labs); ax.set_xlabel('平均测序深度')
    ax.set_ylabel('每样本成本（相对单位）'); ax.set_ylim(0, 11.5)
    ax.legend(fontsize=6.8, loc='upper left'); ax.set_title('（a）每样本成本构成', fontsize=8.5)
    ax = axs[1]
    ax.bar(x, n, 0.6, color='0.5', edgecolor='0', lw=0.5)
    for xi, k in zip(x, n):
        ax.text(xi, k + 25, f'{k}', ha='center', fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels(labs); ax.set_xlabel('平均测序深度')
    ax.set_ylabel('可负担的样本数（预算 1,500）'); ax.set_ylim(0, 1350)
    ax.set_title('（b）固定预算下的训练群规模', fontsize=8.5)
    for d, c, k in zip(ds, cost, n):
        print(d, c, k, f'seq share {0.5 * d / c:.3f}')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_cost_structure.png'); plt.close(fig)


def fig_roadmap():
    """第六章（F18）：基于低深度测序的基因组选择分阶段实施路线（示意）。阶段与内容取自第五章第三节
    “补充八”（三个阶段）、“补充二”/表 5.8、表 5.6、“补充三”“补充七”与第六章第二节（滚动更新）。"""
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4.6); ax.axis('off')
    box, arrow = _flow_helpers(ax)
    W, H, y = 1.78, 1.75, 2.7
    xs = [1.0, 3.0, 5.0, 7.0, 9.0]
    items = [('方案论证', '选择分型方案\n（第五章补充二、\n表 5.8）\n成本核算\n（表 5.6、图 6.1）'),
             ('阶段一', '核心群高深度测序\n建设参考面板\n（第五章补充三）'),
             ('阶段二', '小规模验证：与芯片\n或系谱评估对照，\n前瞻式验证\n（补充七、图 5.9）'),
             ('阶段三', '扩大候选群\n低深度分型，纳入\n常规遗传评估'),
             ('持续更新', '随新数据更新\n参考面板与模型，\n监测准确度与离散度\n（第六章第二节）')]
    for x, (t, body) in zip(xs, items):
        box(x, y, W, H, body, fs=6.8, fc='0.92' if t.startswith('阶段') else 'white')
        ax.text(x, y + H / 2 + 0.22, t, ha='center', fontsize=8)
    for a, b in zip(xs[:-1], xs[1:]):
        arrow(a + W / 2, y, b - W / 2, y)
    ax.annotate('', xy=(xs[1], y - H / 2 - 0.05), xytext=(xs[4], y - H / 2 - 0.05),
                arrowprops=dict(arrowstyle='->', lw=0.8, color='0.35', ls=(0, (3, 2)), connectionstyle='arc3,rad=-0.25'))
    ax.text(5.0, 0.55, '验证不达标或群体结构变化时，回到参考面板建设', ha='center', fontsize=6.8, color='0.3')
    ax.text(5.0, 0.12, '各阶段的投入、周期与验收指标需结合具体育种单位确定（示意）', ha='center', fontsize=6.8)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_roadmap.png'); plt.close(fig)


def fig_pedigree_A():
    """附录二.3（F20）：示例系谱（个体 4 为父女交配后代）及其加性关系矩阵 A（worked_examples.amat）。"""
    from matplotlib.patches import Rectangle, Circle, Polygon
    sys.path.insert(0, HERE)
    import worked_examples as w
    A = w.amat()
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw=dict(width_ratios=[1, 1]))
    ax = axs[0]; ax.set_xlim(0, 6); ax.set_ylim(-0.9, 5.2); ax.set_aspect('equal'); ax.axis('off')
    pos = {1: (1.5, 4.3), 2: (4.5, 4.3), 3: (4.5, 2.5), 4: (3.0, 0.8)}
    r = 0.38
    ax.add_patch(Rectangle((pos[1][0] - r, pos[1][1] - r), 2 * r, 2 * r, fc='white', ec='0', lw=1.0))
    for k in (2, 3):
        ax.add_patch(Circle(pos[k], r, fc='white', ec='0', lw=1.0))
    x4, y4 = pos[4]
    ax.add_patch(Polygon([(x4, y4 + r * 1.2), (x4 + r * 1.2, y4), (x4, y4 - r * 1.2), (x4 - r * 1.2, y4)],
                         fc='0.8', ec='0', lw=1.0))
    for k, (x, y) in pos.items():
        ax.text(x, y, str(k), ha='center', va='center', fontsize=9)
    ax.plot([pos[1][0] + r, pos[2][0] - r], [4.3, 4.3], color='0', lw=0.9)          # 1 × 2
    ax.plot([3.0, 3.0], [4.3, 3.4], color='0', lw=0.9); ax.plot([3.0, 4.5], [3.4, 3.4], color='0', lw=0.9)
    ax.plot([4.5, 4.5], [3.4, 2.5 + r], color='0', lw=0.9)                          # → 3
    ax.plot([1.5, 1.5], [4.3 - r, 1.65], color='0', lw=0.9); ax.plot([1.5, 4.5], [1.65, 1.65], color='0', lw=0.9)
    ax.plot([4.5, 4.5], [2.5 - r, 1.65], color='0', lw=0.9)                         # 1 × 3
    ax.plot([3.0, 3.0], [1.65, y4 + r * 1.2], color='0', lw=0.9)                    # → 4
    ax.text(3.0, -0.85, '方形：雄；圆形：雌；菱形：性别未指定\n（灰色为近交个体，近交系数 F = 0.25）', fontsize=6.8, ha='center')
    ax.set_title('（a）示例系谱（个体 4 为父女交配后代）', fontsize=8.5)
    ax = axs[1]
    ax.imshow(A, cmap='Greys', vmin=0, vmax=1.4)
    for i in range(4):
        for j in range(4):
            v = A[i, j]
            ax.text(j, i, f'{v:.2f}', ha='center', va='center', fontsize=8, color='white' if v > 0.8 else 'black')
    ax.set_xticks(range(4)); ax.set_yticks(range(4))
    labs = [f'个体{i}' for i in range(1, 5)]
    ax.set_xticklabels(labs, fontsize=7.5); ax.set_yticklabels(labs, fontsize=7.5)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(True); sp.set_linewidth(0.6)
    ax.set_title('（b）加性关系矩阵 A', fontsize=8.5)
    print(A)
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_pedigree_A.png'); plt.close(fig)

# ---------------- 补充模拟（今晚任务 X3）：0.1×、0.25× 与 θ 敏感性；数据为 results.json + extra/results_extra.json
EXTRA_PATH = os.path.join(HERE, '..', '模拟案例_SimGBS', 'extra', 'results_extra.json')
DEP_X = [0.1, 0.25, 0.5, 1, 2, 4, 8, 16]


def _extra():
    return json.load(open(EXTRA_PATH, encoding='utf8'))


def _logx_ext(ax):
    ax.set_xscale('log', base=2); ax.set_xticks(DEP_X)
    ax.set_xticklabels(['0.1', '0.25', '0.5', '1', '2', '4', '8', '16'])
    ax.minorticks_off(); ax.set_xlabel('平均测序深度（×）')


def fig_extra_budget():
    """X3(a)：固定预算（1,500 单位，成本 1 + 0.5d）下的预测准确度，0.1×–16×；空心为补充模拟。"""
    ex = _extra()
    rows = sorted(res['budget'] + ex['budget'], key=lambda r: r['depth'])
    d = np.array([r['depth'] for r in rows]); a = np.array([r['acc'] for r in rows]); sd = np.array([r['acc_sd'] for r in rows])
    new = np.isin(d, [0.1, 0.25])
    fig, ax = plt.subplots(figsize=(4.8, 3.2))
    ax.plot(d, a, color='0', lw=1.1, zorder=1)
    ax.errorbar(d[~new], a[~new], yerr=sd[~new], fmt='o', color='0', ms=4.5, capsize=2.5, lw=0.8, label='原模拟（0.5×–16×）', zorder=2)
    ax.errorbar(d[new], a[new], yerr=sd[new], fmt='o', mfc='white', mec='0', color='0', ms=5, capsize=2.5, lw=0.8,
                label='补充模拟（0.1×、0.25×）', zorder=3)
    for x, y, e, r in zip(d, a, sd, rows):
        ax.text(x, y - e - 0.03, 'n = %d' % r['n_train'], ha='center', fontsize=6.8)
    _logx_ext(ax); ax.set_ylabel('预测准确度'); ax.set_ylim(0.35, 0.85)
    ax.legend(fontsize=7.5, loc='lower center')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_extra_budget.png'); plt.close(fig)
    for r in rows:
        print(r['depth'], r['n_train'], round(r['acc'], 4), round(r['acc_sd'], 4))


def fig_extra_gs():
    """X3(b)：GBLUP 预测准确度随深度（0.1×–16×），四种方法；0.1×、0.25× 为补充模拟。"""
    ex = _extra()
    rows = [r for r in res['gs'] + ex['gs'] if r['depth'] not in ('true', 'chip10')]
    fig, ax = plt.subplots(figsize=(4.8, 3.4))
    for m in ['硬判', '期望剂量', '深度校正GRM', 'LD填充']:
        xs = [d for d in DEP_X if any(float(r['depth']) == d and r['method'] == m for r in rows)]
        ys = [next(r['acc'] for r in rows if float(r['depth']) == d and r['method'] == m) for d in xs]
        ax.plot(xs, ys, label=LAB[m], lw=1.2, ms=4, **STY[m])
        print(m, [round(y, 3) for y in ys])
    base = {r['method']: r['acc'] for r in res['gs'] if r['depth'] in ('true', 'chip10')}
    ax.axhline(base['真实基因型'], color='0', lw=0.7, ls=(0, (4, 3)))
    ax.text(0.1, base['真实基因型'] + 0.015, f"真实基因型 {base['真实基因型']:.3f}", fontsize=7)
    ax.axvspan(0.08, 0.35, color='0.92', zorder=0)
    ax.text(0.16, 0.02, '补充模拟', ha='center', fontsize=7, color='0.3')
    _logx_ext(ax); ax.set_xlim(0.08, 20); ax.set_ylabel('预测准确度'); ax.set_ylim(0, 0.9)
    ax.legend(fontsize=7, loc='lower right')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_extra_gs.png'); plt.close(fig)


def fig_extra_theta():
    """X3(c)：θ（每 Morgan 状态切换强度）敏感性：HMM 填充 r² 对 θ，两组个体 × 0.5×、1×。"""
    ex = _extra()
    th = ex['theta']
    sets = []
    for r in th:
        if r['set'] not in sets:
            sets.append(r['set'])
    lab = {sets[0]: '独立个体（G0 非参考，n = 320）', sets[1]: '被评估目标群前 200 个体'}
    sty = {(sets[0], 0.5): dict(color='0', ls='-', marker='o', mfc='white'), (sets[0], 1.0): dict(color='0', ls='-', marker='o'),
           (sets[1], 0.5): dict(color='0.5', ls='--', marker='s', mfc='white'), (sets[1], 1.0): dict(color='0.5', ls='--', marker='s')}
    fig, ax = plt.subplots(figsize=(4.8, 3.3))
    for s in sets:
        for dep in (0.5, 1.0):
            rr = sorted([r for r in th if r['set'] == s and r['depth'] == dep], key=lambda r: r['theta'])
            ax.plot([r['theta'] for r in rr], [r['r2'] for r in rr], lw=1.1, ms=4, label=f'{lab[s]}，{dep:g}×', **sty[(s, dep)])
    ax.axvline(25, ymin=0.78, ymax=1.0, color='0.4', lw=0.7, ls=':')
    ax.text(27, 0.82, 'θ = 25（书中取值）', fontsize=7)
    ax.set_xscale('log'); ax.set_xticks([5, 10, 25, 50, 100, 200, 400, 800, 1600])
    ax.set_xticklabels(['5', '10', '25', '50', '100', '200', '400', '800', '1600']); ax.minorticks_off()
    ax.set_xlabel('状态切换强度 θ（每 Morgan）'); ax.set_ylabel('填充 r²（位点平均）'); ax.set_ylim(0, 1.02)
    ax.legend(fontsize=6.8, loc='lower left')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_extra_theta.png'); plt.close(fig)


if __name__ == '__main__':
    names = [k for k in globals() if k.startswith('fig_')] if sys.argv[1] == 'all' else [sys.argv[1]]
    for n in names:
        globals()[n]()
