import json, sys, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

res = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'font.family': ['Songti SC'], 'axes.unicode_minus': False, 'font.size': 10,
                     'axes.spines.top': False, 'axes.spines.right': False, 'savefig.dpi': 300,
                     'axes.linewidth': 0.8, 'legend.frameon': False})
DEP = [0.5, 1, 2, 4, 8, 16]
STY = {'硬判': dict(color='0.55', marker='s', ls='--'), '期望剂量': dict(color='0.3', marker='^', ls='-.'),
       'LD填充': dict(color='0.0', marker='o', ls='-'), '深度校正GRM': dict(color='0.15', marker='D', ls=':')}
LAB = {'硬判': '硬判基因型', '期望剂量': '期望剂量（无 LD）', 'LD填充': '参考单倍型 HMM 填充（参考面板）', '深度校正GRM': '深度校正 GRM'}

def series(rows, method, key):
    xs, ys = [], []
    for d in DEP:
        v = [r[key] for r in rows if r['method'] == method and float(r['depth']) == d]
        if v: xs.append(d); ys.append(np.mean(v))
    return xs, ys

def logx(ax):
    ax.set_xscale('log', base=2); ax.set_xticks(DEP); ax.set_xticklabels(['0.5', '1', '2', '4', '8', '16'])
    ax.set_xlabel('平均测序深度（×）')

# 图 3.x 填充精度
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0))
for m in ['硬判', '期望剂量', 'LD填充']:
    for ax, key in zip(axs, ['r2', 'concord']):
        x, y = series(res['imp'], m, key); ax.plot(x, y, label=LAB[m], lw=1.2, ms=4, **STY[m])
axs[0].set_ylabel('剂量相关 $r^2$'); axs[1].set_ylabel('基因型一致率')
for ax, t in zip(axs, ['（a）', '（b）']): logx(ax); ax.set_title(t, loc='left', fontsize=10); ax.set_ylim(0, 1.02)
axs[1].legend(loc='lower right', fontsize=8)
fig.tight_layout(); fig.savefig(f'{OUT}/fig_imp_depth.png'); plt.close(fig)

# 图 3.x MAF 分层
bins = [r['maf'] for r in res['maf'] if r['method'] == 'LD填充' and r['depth'] == 1.0]
fig, ax = plt.subplots(figsize=(4.6, 3.0))
gl = ['0.5', '0.4', '0.25', '0.1', '0.0', '0.0']
for d, g, mk in zip([0.5, 1, 2, 4, 16], ['0.65', '0.45', '0.3', '0.15', '0.0'], ['v', 's', '^', 'D', 'o']):
    y = [next(r['r2'] for r in res['maf'] if r['method'] == 'LD填充' and r['depth'] == d and r['maf'] == b) for b in bins]
    ax.plot(range(len(bins)), y, color=g, marker=mk, lw=1.1, ms=4, label=f'{d:g}×')
y = [next(r['r2'] for r in res['maf'] if r['method'] == '期望剂量' and r['depth'] == 1.0 and r['maf'] == b) for b in bins]
ax.plot(range(len(bins)), y, color='0.5', ls='--', marker='x', lw=1, ms=4, label='1×（无 LD）')
ax.set_xticks(range(len(bins))); ax.set_xticklabels([b.replace('-', '–') for b in bins], fontsize=8)
ax.set_xlabel('次等位基因频率（MAF）区间'); ax.set_ylabel('剂量相关 $r^2$'); ax.set_ylim(0, 1.02)
ax.legend(fontsize=7.5, ncol=2, loc='lower right')
fig.tight_layout(); fig.savefig(f'{OUT}/fig_imp_maf.png'); plt.close(fig)

# 图 3.x 参考面板规模
rs = res['refsize']
fig, ax = plt.subplots(figsize=(4.2, 2.8))
x = [r['n_ref'] for r in rs]
ax.plot(x, [r['r2'] for r in rs], 'o-', color='0', lw=1.2, ms=4, label='剂量相关 $r^2$')
ax.plot(x, [r['concord'] for r in rs], 's--', color='0.5', lw=1.2, ms=4, label='基因型一致率')
e = next(r for r in res['imp'] if r['method'] == '期望剂量' and r['depth'] == 1.0 and r['rep'] == 1)
ax.axhline(e['r2'], color='0.6', lw=0.8, ls=':'); ax.text(x[-1], e['r2'] + 0.02, '无参考面板（期望剂量）$r^2$', ha='right', fontsize=7.5, color='0.4')
ax.set_xscale('log'); ax.set_xticks(x); ax.set_xticklabels([str(v) for v in x])
ax.set_xlabel('参考面板个体数（高深度，取自 G0）'); ax.set_ylabel('1× 下的填充精度'); ax.set_ylim(0, 1.02)
ax.legend(fontsize=8, loc='center right')
fig.tight_layout(); fig.savefig(f'{OUT}/fig_imp_ref.png'); plt.close(fig)

# 图 4.x GRM
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0))
for m in ['硬判', '期望剂量', 'LD填充', '深度校正GRM']:
    for ax, key in zip(axs, ['diag_mean', 'off_slope']):
        x, y = series(res['grm'], m, key); ax.plot(x, y, label=LAB[m], lw=1.2, ms=4, **STY[m])
gt = next(r for r in res['grm'] if r['method'] == '真实基因型')
axs[0].axhline(gt['diag_mean'], color='0.6', lw=0.8, ls=':'); axs[1].axhline(1.0, color='0.6', lw=0.8, ls=':')
axs[0].set_ylabel('对角元均值'); axs[1].set_ylabel('非对角元回归系数（对真实 GRM）')
for ax, t in zip(axs, ['（a）', '（b）']): logx(ax); ax.set_title(t, loc='left', fontsize=10)
axs[1].legend(fontsize=7.5, loc='center left', bbox_to_anchor=(0.02, 0.55))
fig.tight_layout(); fig.savefig(f'{OUT}/fig_grm.png'); plt.close(fig)

# 图 5.x GBLUP 准确度
fig, ax = plt.subplots(figsize=(4.8, 3.2))
for m in ['硬判', '期望剂量', '深度校正GRM', 'LD填充']:
    x, y = series(res['gs'], m, 'acc'); ax.plot(x, y, label=LAB[m], lw=1.2, ms=4, **STY[m])
t = next(r for r in res['gs'] if r['method'] == '真实基因型'); c = next(r for r in res['gs'] if r['depth'] == 'chip10')
ax.axhline(t['acc'], color='0', lw=0.8, ls=':'); ax.text(0.5, t['acc'] + 0.01, '真实基因型', fontsize=7.5)
ax.axhline(c['acc'], color='0.5', lw=0.8, ls=':'); ax.text(0.5, c['acc'] - 0.035, '10% 位点（无误差）', fontsize=7.5, color='0.4')
logx(ax); ax.set_ylabel('验证群预测准确度 $r(\\hat{g},g)$')
ax.legend(fontsize=7.5, loc='lower right')
fig.tight_layout(); fig.savefig(f'{OUT}/fig_gs_depth.png'); plt.close(fig)

# 图 5.x 固定预算
b = res['budget']
fig, ax = plt.subplots(figsize=(4.8, 3.2))
x = [r['depth'] for r in b]; y = [r['acc'] for r in b]; e = [r['acc_sd'] for r in b]
ax.errorbar(x, y, yerr=e, fmt='o-', color='0', lw=1.2, ms=4, capsize=3)
for xi, yi, r in zip(x, y, b):
    ax.annotate(f"n={r['n_train']}", (xi, yi), textcoords='offset points', xytext=(6, 4), ha='left', fontsize=7.5)
logx(ax); ax.set_ylabel('验证群预测准确度')
lo = min(y) - max(e) - 0.05; ax.set_ylim(lo, max(y) + max(e) + 0.06)
fig.tight_layout(); fig.savefig(f'{OUT}/fig_budget.png'); plt.close(fig)
print('figs done')
