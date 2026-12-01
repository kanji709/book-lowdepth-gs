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
    logx(ax); ax.set_ylabel('REML 估计的名义遗传力 $\\hat{h}^2$'); ax.set_ylim(0, 1.45); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.legend(fontsize=7.5, loc='upper right')
    fig.tight_layout(); fig.savefig(f'{OUT}/fig_h2_depth.png'); plt.close(fig)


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


if __name__ == '__main__':
    names = [k for k in globals() if k.startswith('fig_')] if sys.argv[1] == 'all' else [sys.argv[1]]
    for n in names:
        globals()[n]()
