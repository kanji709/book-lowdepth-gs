"""第一、二章插图（流程示意图 + 基于绵羊基因组/SimGBS 的数据图）"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from scipy.stats import poisson, binom

OUT = sys.argv[1]; SIM = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'font.family': ['Songti SC'], 'axes.unicode_minus': False, 'font.size': 9,
                     'savefig.dpi': 300, 'axes.linewidth': 0.8, 'legend.frameon': False,
                     'axes.spines.top': False, 'axes.spines.right': False})
F1, F2, F3 = '0.93', '0.82', '0.68'   # 填充灰度

def canvas(w, h):
    fig = plt.figure(figsize=(w, h)); ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w * 10); ax.set_ylim(0, h * 10); ax.axis('off'); return fig, ax

def box(ax, x, y, w, h, text, fc=F1, fs=8.5, bold=False, ec='0.15', lw=0.9, ls='-'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.8', fc=fc, ec=ec, lw=lw, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=fs, fontweight='bold' if bold else 'normal', linespacing=1.35)
    return (x, y, w, h)

def arr(ax, p, q, rad=0.0, lw=1.0, style='-|>', color='0.15', ls='-'):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=9, lw=lw, color=color, ls=ls,
                                 connectionstyle=f'arc3,rad={rad}', shrinkA=1, shrinkB=1))

R = lambda b: (b[0] + b[2], b[1] + b[3] / 2)
L = lambda b: (b[0], b[1] + b[3] / 2)
T = lambda b: (b[0] + b[2] / 2, b[1] + b[3])
B = lambda b: (b[0] + b[2] / 2, b[1])

def save(fig, name):
    fig.savefig(f'{OUT}/{name}.png', bbox_inches='tight', pad_inches=0.05); plt.close(fig)

# ---------------------------------------------------------------- 图 1.1 基因组选择基本流程
fig, ax = canvas(6.3, 3.3)
a = box(ax, 1, 17, 13, 9, '参考群体\n表型 + 基因型', F2, bold=True)
b = box(ax, 18, 17, 14, 9, '模型训练\nGBLUP / 贝叶斯 /\n机器学习')
c = box(ax, 36, 17, 12, 9, '标记效应或\n关系矩阵')
d = box(ax, 18, 3, 14, 8, '候选群体\n仅基因型（早期）', F2, bold=True)
e = box(ax, 36, 3, 12, 8, '预测 GEBV')
f = box(ax, 51, 3, 11, 8, '早期选择\n与配种', F3)
for p_, q_ in [(R(a), L(b)), (R(b), L(c)), (R(d), L(e)), (R(e), L(f))]: arr(ax, p_, q_)
arr(ax, B(c), T(e))
ax.plot([56.5, 56.5, 7.5], [11.2, 30, 30], color='0.15', lw=1.0)
arr(ax, (7.5, 30), T(a))
ax.text(32, 30.8, '后代获得表型后加入参考群体，模型逐代更新', ha='center', fontsize=7.5, color='0.3')
ax.text(7.5, 13, '表型测定周期长', fontsize=7.5, ha='center', color='0.35')
ax.text(25, 13.7, '无需等待表型', fontsize=7.5, ha='center', color='0.35')
save(fig, 'f1_1')

# ---------------------------------------------------------------- 图 1.2 芯片 vs 低深度测序
fig, ax = canvas(6.3, 3.1)
ax.text(1, 27.5, '（a）SNP 芯片', fontsize=9, fontweight='bold')
ax.text(1, 14.5, '（b）低深度测序', fontsize=9, fontweight='bold')
row1 = ['DNA 提取', '芯片杂交\n（固定探针）', '离散基因型\n0/1/2', '质量控制', '基因组选择']
row2 = ['DNA 提取', '建库与测序\n0.5×–2×', '读段比对与\n基因型似然', '基因型填充\n（参考面板）', '基因组选择']
xs = [1, 13.5, 26, 38.5, 51]
for k, (row, y) in enumerate([(row1, 18), (row2, 5)]):
    bs = [box(ax, x, y, 10.5, 7.5, t, F3 if i == 3 and k == 1 else (F2 if i == 4 else F1)) for i, (x, t) in enumerate(zip(xs, row))]
    for p, q in zip(bs[:-1], bs[1:]): arr(ax, R(p), L(q))
ax.text(32, 1.2, '成本：芯片设计与批量生产的固定成本 → 测序量与建库成本；信息：已知位点 → 开放式检测（含新变异）', ha='center', fontsize=7.2, color='0.3')
save(fig, 'f1_2')

# ---------------------------------------------------------------- 图 1.3 测序深度与样本规模（固定预算）
fig, ax = plt.subplots(figsize=(4.6, 3.0))
d = np.linspace(0.25, 16, 300)
for ratio, g, ls in [(0.25, '0', '-'), (0.5, '0.35', '--'), (1.0, '0.6', '-.')]:
    n = 1000 / (1 + ratio * d)
    ax.plot(d, n, color=g, ls=ls, lw=1.3, label=f'$\\alpha/C_0={ratio:g}$')
ax.set_xscale('log', base=2); ax.set_xticks([0.25, 0.5, 1, 2, 4, 8, 16]); ax.set_xticklabels(['0.25', '0.5', '1', '2', '4', '8', '16'])
ax.set_xlabel('单样本平均测序深度 $d$（×）'); ax.set_ylabel('可测定样本数（相对值）')
ax.text(4.5, 760, '$n=B/(C_0+\\alpha d)$', fontsize=9)
ax.legend(fontsize=8, loc='lower left')
fig.tight_layout(); save(fig, 'f1_3')

# ---------------------------------------------------------------- 图 1.4 低深度数据特征与基因型概率计算
fig = plt.figure(figsize=(6.3, 2.6))
ax1 = fig.add_axes([0.07, 0.2, 0.33, 0.7])
k = np.arange(0, 7); w = 0.27
for i, (lam, g) in enumerate([(0.5, '0.75'), (1, '0.45'), (2, '0.1')]):
    ax1.bar(k + (i - 1) * w, poisson.pmf(k, lam), width=w, color=g, label=f'{lam:g}×')
ax1.set_xlabel('位点读段数'); ax1.set_ylabel('位点比例'); ax1.legend(fontsize=7.5); ax1.set_title('（a）覆盖分布（泊松）', fontsize=9, loc='left')
ax2 = fig.add_axes([0.43, 0.0, 0.57, 1.0]); ax2.set_xlim(0, 36); ax2.set_ylim(0, 26); ax2.axis('off')
ax2.text(0.5, 23.5, '（b）基因型概率计算', fontsize=9)
b1 = box(ax2, 0.5, 13, 9, 7, '读段\n$a$ 条替代\n$k-a$ 条参考', F1, fs=7.5)
b2 = box(ax2, 13, 13, 10, 7, '基因型似然\n$P(D\\mid g)$\n二项模型', F1, fs=7.5)
b3 = box(ax2, 26, 13, 9.5, 7, '群体先验\n$P(g)$\nHWE / LD', F1, fs=7.5)
b4 = box(ax2, 6.5, 2, 11, 7, '后验概率\n$P(g\\mid D)$', F2, fs=7.5)
b5 = box(ax2, 21.5, 2, 13, 7, '期望剂量\n$E[g]=P_1+2P_2$', F3, fs=7.5)
arr(ax2, R(b1), L(b2)); arr(ax2, B(b2), T(b4)); arr(ax2, B(b3), (17.5, 9.2), rad=-0.2); arr(ax2, R(b4), L(b5))
save(fig, 'f1_4')

# ---------------------------------------------------------------- 图 1.5 信息流比较（分层）
fig, ax = canvas(6.3, 3.6)
layers = ['样本制备', '数据产生', '基因型表示', '质量控制', '关系矩阵', '模型训练']
chip = ['DNA 提取', '芯片杂交，固定位点', '离散值 0/1/2', '检出率、MAF 过滤', 'VanRaden GRM', 'GBLUP / 贝叶斯']
lds = ['DNA 提取、建库', '低深度测序（0.5×–2×）', '基因型似然 / 后验概率', '深度、质量、批次校正', '填充剂量 / 深度校正 GRM', '概率输入的预测模型']
for i, (ly, c1, c2) in enumerate(zip(layers, chip, lds)):
    y = 30 - i * 5.2
    ax.text(5, y + 1.9, ly, ha='center', va='center', fontsize=8.5, fontweight='bold')
    b1 = box(ax, 11, y, 21, 3.8, c1, F1, fs=8); b2 = box(ax, 40, y, 22, 3.8, c2, F2, fs=8)
    if i < 5:
        arr(ax, B(b1), (21.5, y - 1.3)); arr(ax, B(b2), (51, y - 1.3))
ax.text(21.5, 35, 'SNP 芯片', ha='center', fontsize=9, fontweight='bold'); ax.text(51, 35, '低深度测序', ha='center', fontsize=9, fontweight='bold')
ax.text(36, 14.6, '确定性\n↔\n概率性', ha='center', va='center', fontsize=7.5, color='0.35')
save(fig, 'f1_5')

# ---------------------------------------------------------------- 图 1.6 五阶段流程
fig, ax = canvas(6.3, 2.3)
# 2026-12-10：①② 与第一章段 153、157 的阶段名一致（比对归入第 2 阶段）
st = [('① 低深度测序', 'FASTQ'), ('② 比对与变异检测', 'BAM → VCF（GL/GP）'), ('③ 基因型填充', '剂量矩阵'),
      ('④ 关系矩阵构建', 'G 矩阵'), ('⑤ 模型训练与预测', 'GEBV')]
bs = []
for i, (t, o) in enumerate(st):
    x = 0.8 + i * 12.5
    bs.append(box(ax, x, 10, 10.5, 7.5, t, [F1, F1, F2, F2, F3][i], fs=8.5, bold=True))
    ax.text(x + 5.25, 7.2, o, ha='center', fontsize=7.8, color='0.3')
for p, q in zip(bs[:-1], bs[1:]): arr(ax, R(p), L(q))
ax.text(32, 2.5, '数据层（①②）→ 推断层（③）→ 协方差层（④）→ 决策层（⑤）', ha='center', fontsize=8, color='0.25')
save(fig, 'f1_6')

# ---------------------------------------------------------------- 图 1.7 核心科学问题框架
fig, ax = canvas(6.3, 3.8)
c = box(ax, 22, 16, 19, 6, '在信息不完备条件下\n实现可靠的遗传评估', F3, fs=9, bold=True)
items = [('（一）基因型不确定性\n传播与方差偏差', 1, 29), ('（二）缺失机制与\n可识别性', 22.5, 29.5), ('（三）参考面板依赖\n与跨群体推广', 44, 29),
         ('（四）误差累积与\n算法鲁棒性', 1, 15.5), ('（五）高维矩阵计算\n与数据压缩', 44, 15.5),
         ('（六）统计稳健性与\n可解释性', 8, 2), ('（七）多模态整合与\n智能化分析', 37, 2)]
for t, x, y in items:
    ax.plot([x + 9, 31.5], [y + 3, 19], color='0.55', lw=0.8, zorder=0)
    box(ax, x, y, 18, 6, t, F1, fs=8)
c = box(ax, 22, 16, 19, 6, '在信息不完备条件下\n实现可靠的遗传评估', F3, fs=9, bold=True)
ax.text(62, 32, '数据层', fontsize=7.5, color='0.4', ha='right'); ax.text(62, 18.5, '算法层', fontsize=7.5, color='0.4', ha='right'); ax.text(62, 5, '模型与应用层', fontsize=7.5, color='0.4', ha='right')
save(fig, 'f1_7')

# ---------------------------------------------------------------- 图 1.8 未来发展方向
fig, ax = canvas(6.3, 2.9)
# 2026-12-10：标签与第一章段 252–257 的五项一致（原“方法创新”“无比对基因型识别”“多物种、多环境常态化基因组评估”正文无对应）
cols = [('测序与建模', ['信号层级建模\n（利用原始测序信号）', '自适应测序\n（调整测序资源分配）']),
        ('计算与平台', ['边缘计算与现场分析', '全球共享与标准化\n（开放参考库、云协同）']),
        ('伦理与治理', ['数据共享的\n法规建设', '隐私保护计算'])]
for i, (h, its) in enumerate(cols):
    x = 2 + i * 21
    box(ax, x, 21, 18, 5.5, h, F3, fs=9, bold=True)
    for j, t in enumerate(its):
        b = box(ax, x, 12 - j * 9.5 + 0.5, 18, 7, t, F1, fs=8)
    if i < 2: arr(ax, (x + 18.3, 23.7), (x + 20.7, 23.7))
save(fig, 'f1_8')

# ---------------------------------------------------------------- 图 1.9 本书逻辑结构
fig, ax = canvas(6.3, 3.4)
lv = [('理论基础', ['第一章 导论与研究背景', '第二章 低深度测序数据的特征与获取'], F1),
      ('核心方法', ['第三章 低深度测序的数据解析与基因型重建', '第四章 基于低深度测序的基因组关系矩阵'], F2),
      ('建模与应用', ['第五章 低深度测序在基因组选择中的建模与应用'], F3),
      ('前景展望', ['第六章 应用前景与发展趋势'], F1)]
y = 26
prev = None
for name, chs, fc in lv:
    ax.text(5, y + 2.5, name, ha='center', va='center', fontsize=9, fontweight='bold')
    n = len(chs); w = 46 / n - (1.5 if n > 1 else 0)
    bs = [box(ax, 11 + i * (w + 3), y, w, 5, t, fc, fs=8) for i, t in enumerate(chs)]
    if prev is not None: arr(ax, (36, prev - 0.3), (36, y + 5.3))
    prev = y; y -= 8
save(fig, 'f1_9')

# ---------------------------------------------------------------- 图 2.1 高通量测序原理
fig, ax = canvas(6.3, 2.3)
st = ['DNA 片段化', '末端修复与\n接头连接', '固定与簇扩增\n（桥式 / DNB）', '边合成边测序\n（循环荧光）', '信号识别与\n碱基判读']
bs = [box(ax, 0.8 + i * 12.5, 9, 10.5, 8, t, F1 if i < 4 else F2, fs=8.3) for i, t in enumerate(st)]
for p, q in zip(bs[:-1], bs[1:]): arr(ax, R(p), L(q))
ax.text(57.5, 4.5, '→ FASTQ\n（序列 + 质量值）', ha='center', fontsize=7.8, color='0.3')
for i, t in enumerate(['超声 / 酶切', '文库', '数百万簇', '每轮读一个碱基', '']):
    ax.text(6 + i * 12.5, 4.5, t, ha='center', fontsize=7.5, color='0.4')
save(fig, 'f2_1')

# ---------------------------------------------------------------- 图 2.2 高深度 vs 低深度信息结构
rng = np.random.default_rng(1)
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.4), sharey=True)
for ax, dep, t in [(axs[0], 30, '（a）高深度（30×）'), (axs[1], 1, '（b）低深度（1×）')]:
    lam = rng.gamma(4, dep / 4, (12, 60))
    D = rng.poisson(lam)
    im = ax.imshow(np.where(D == 0, np.nan, np.minimum(D, 40)), cmap='Greys', vmin=0, vmax=40 if dep > 5 else 4, aspect='auto', interpolation='nearest')
    ax.set_facecolor('white'); ax.set_title(t, fontsize=9, loc='left'); ax.set_xlabel('位点'); ax.set_xticks([])
    ax.set_yticks([]);
    for s in ax.spines.values(): s.set_visible(True)
    ax.text(59, 13.3, f'缺失 {np.mean(D == 0):.0%}', ha='right', fontsize=7.5)
axs[0].set_ylabel('个体')
fig.text(0.5, -0.04, '灰度表示读段数（空白为无读段）；示意数据', ha='center', fontsize=7.5, color='0.35')
fig.tight_layout(); save(fig, 'f2_2')

# ---------------------------------------------------------------- 图 2.3 芯片 vs LDS 矩阵（SimGBS 数据）
N, M, Fn, Q = np.loadtxt(f'{SIM}/dims.txt', dtype=int)
H = np.fromfile(f'{SIM}/haps.u8', dtype=np.uint8).reshape(2 * N, M)
info = np.loadtxt(f'{SIM}/snpinfo.txt', dtype=np.int64)
Dp = np.fromfile(f'{SIM}/depth_1.0_rep1.u16', dtype=np.uint16).reshape(Fn, N).T
ids = np.arange(420, 440); cols = np.where(info[:, 0] == 1)[0]
Hs = H.reshape(N, 2, M)[ids]
f = Hs.mean((0, 1)); cols = cols[(f[cols] > 0.1) & (f[cols] < 0.9)][100:160]
G = Hs[:, :, cols].sum(1)
dep = Dp[ids][:, info[cols, 2] - 1].astype(int)
r2 = np.random.default_rng(3); m = r2.binomial(dep, 0.5)
alt = m * Hs[:, 0, cols] + (dep - m) * Hs[:, 1, cols]
e = 0.01; pa = np.array([e, .5, 1 - e])
gl = np.exp((dep - alt)[..., None] * np.log(1 - pa) + alt[..., None] * np.log(pa))
p = Hs[:, :, cols].mean((0, 1)); pr = np.stack([(1 - p) ** 2, 2 * p * (1 - p), p ** 2], -1)
post = gl * pr; post /= post.sum(-1, keepdims=True); dos = post[..., 1] + 2 * post[..., 2]
dos = np.where(dep == 0, np.nan, dos)
fig, axs = plt.subplots(2, 1, figsize=(6.3, 3.6))
axs[0].imshow(G, cmap='Greys', vmin=-0.3, vmax=2, aspect='auto', interpolation='nearest')
axs[0].set_title('（a）芯片 / 真实基因型：完整的离散矩阵（0/1/2）', fontsize=9, loc='left')
cm = plt.get_cmap('Greys').copy(); cm.set_bad('white')
im = axs[1].imshow(dos, cmap=cm, vmin=-0.3, vmax=2, aspect='auto', interpolation='nearest')
axs[1].set_title(f'（b）1× GBS：稀疏的期望剂量矩阵（空白为无读段，占 {np.mean(dep == 0):.0%}）', fontsize=9, loc='left')
for a in axs:
    a.set_xticks([]); a.set_yticks([]); a.set_ylabel('个体', fontsize=8)
    for s in a.spines.values(): s.set_visible(True)
axs[1].set_xlabel('SNP 位点（绵羊 24 号染色体，SimGBS 模拟）', fontsize=8)
cb = fig.colorbar(im, ax=axs, fraction=0.025, pad=0.01); cb.set_label('基因型 / 剂量', fontsize=8)
save(fig, 'f2_3')

# ---------------------------------------------------------------- 图 2.4 系统性缺失形成机制
fig, ax = canvas(6.3, 3.0)
src = [('化学反应', 'GC 偏倚、扩增效率'), ('文库构建', '酶切位点、片段筛选、PCR'), ('比对算法', '重复序列、结构变异'), ('过滤阈值', '深度、MAPQ、碱基质量')]
bs = []
for i, (a_, b_) in enumerate(src):
    bs.append(box(ax, 1, 24 - i * 7, 20, 5.5, f'{a_}\n{b_}', F1, fs=8))
# 2026-12-10：原标“非随机缺失”（书中即 MNAR），而这些来源都是可观测因素，按段 500 属 MAR，改为“系统性缺失（非 MCAR）”
mid = box(ax, 27, 11.5, 14, 9, '观测指示矩阵\n$O_{ij}$\n系统性缺失\n（非 MCAR）', F3, fs=8, bold=True)
for b in bs: arr(ax, R(b), L(mid), style='-|>', lw=0.8)
eff = [('等位基因频率偏差', 22), ('方差压缩、协方差扭曲', 14), ('填充与预测误差', 6)]
for t, y in eff:
    b = box(ax, 47, y, 15, 5.5, t, F2, fs=8); arr(ax, R(mid), L(b), lw=0.8)
save(fig, 'f2_4')

# ---------------------------------------------------------------- 图 2.5 GC 含量与覆盖度（GC 分布为实测，覆盖曲线为示意）
gcs = np.concatenate([np.load(f'gcsel_{c}.npy') for c in ('24', '25', '26')])
fig, ax = plt.subplots(figsize=(4.8, 3.0))
ax.hist(gcs, bins=np.linspace(0.2, 0.85, 40), color='0.82', edgecolor='white', density=True)
ax.set_xlabel('片段 GC 含量'); ax.set_ylabel('片段密度（柱状图）')
ax2 = ax.twinx(); ax2.spines['right'].set_visible(True)
g = np.linspace(0.2, 0.85, 200)
ax2.plot(g, np.exp(-((g - 0.50) / 0.17) ** 2), color='0', lw=1.4)
ax2.set_ylabel('相对覆盖度（示意曲线）'); ax2.set_ylim(0, 1.1)
ax.text(0.21, ax.get_ylim()[1] * 0.92, f'ApeKI 片段（65–195 bp）\nn = {len(gcs):,}', fontsize=7.5)
fig.tight_layout(); save(fig, 'f2_5')

# ---------------------------------------------------------------- 图 2.6 重复序列比对歧义
fig, ax = canvas(6.3, 2.2)
ax.plot([2, 61], [8, 8], color='0.2', lw=2)
for x in (8, 28, 48):
    ax.add_patch(Rectangle((x, 6.8), 8, 2.4, fc='0.6', ec='0.2'))
    ax.text(x + 4, 4.5, '重复拷贝', ha='center', fontsize=7.5)
ax.text(1, 9.5, '参考基因组', fontsize=8)
rd = box(ax, 26, 16, 12, 3, '读段', F3, fs=8)
for x in (12, 32, 52): arr(ax, B(rd), (x, 9.6), lw=0.8, ls='--')
ax.text(46, 17, '多个位置匹配得分相同\n→ MAPQ ≈ 0，读段被过滤或随机分配', fontsize=7.8)
save(fig, 'f2_6')

# ---------------------------------------------------------------- 图 2.7 结构变异导致的比对空洞
rng = np.random.default_rng(7)
D = rng.poisson(rng.gamma(4, 1 / 4, (16, 80)) * 1.5)
D[:, 34:46] = 0                                  # 群体共有的缺失（参考中存在、样本中缺失的片段）
D[3:7, 58:63] = 0; D[11:13, 12:16] = 0            # 个体特异的结构差异
fig, ax = plt.subplots(figsize=(6.3, 2.3))
cm = plt.get_cmap('Greys').copy(); cm.set_bad('white')
ax.imshow(np.where(D == 0, np.nan, D), cmap=cm, vmin=0, vmax=5, aspect='auto', interpolation='nearest')
ax.axvspan(33.5, 45.5, color='none', ec='0', lw=1, ls='--')
ax.text(39.5, -1.3, '结构性缺失带', ha='center', fontsize=8)
ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel('基因组位置（示意）'); ax.set_ylabel('个体')
for s in ax.spines.values(): s.set_visible(True)
fig.tight_layout(); save(fig, 'f2_7')

# ---------------------------------------------------------------- 图 2.8 ApeKI 位点分布（绵羊 24–26 号染色体，实测）
dg = json.load(open('digest.json'))
fig, axs = plt.subplots(2, 1, figsize=(6.3, 3.4), sharex=False)
off = 0; ticks = []
for c in ('24', '25', '26'):
    s = np.array(dg['chr'][c]['site_per_mb']); sel = np.array(dg['chr'][c]['sel_per_mb']); gc = np.array(dg['chr'][c]['gc'])
    x = off + np.arange(len(s))
    axs[0].bar(x, s / 1000, width=1, color='0.55'); axs[0].bar(x, sel / 1000, width=1, color='0.1')
    axs[1].plot(x, gc * 100, color='0.2', lw=0.9)
    ticks.append((off + len(s) / 2, f'{c} 号染色体')); off += len(s) + 3
for a in axs:
    a.set_xticks([t[0] for t in ticks]); a.set_xticklabels([t[1] for t in ticks]); a.set_xlim(-1, off)
axs[0].set_ylabel('位点数（千 / Mb）'); axs[1].set_ylabel('GC 含量（%）')
axs[0].legend(['全部 ApeKI 酶切位点', '65–195 bp 片段'], fontsize=7.5, ncol=2, loc='upper right')
fig.tight_layout(); save(fig, 'f2_8')

# ---------------------------------------------------------------- 图 2.9 片段长度分布与片段筛选（实测酶切）
lens = np.concatenate([np.load(f'lens_{c}.npy') for c in ('24', '25', '26')])
fig, ax = plt.subplots(figsize=(4.8, 3.0))
bins = np.logspace(np.log10(5), np.log10(20000), 70)
ax.hist(lens, bins=bins, color='0.7', edgecolor='white')
ax.axvspan(65, 195, color='0.25', alpha=0.25)
ax.set_xscale('log'); ax.set_xlabel('酶切片段长度（bp）'); ax.set_ylabel('片段数')
frac = np.mean((lens >= 65) & (lens <= 195))
ax.text(200, ax.get_ylim()[1] * 0.85, f'筛选区间 65–195 bp\n占全部片段 {frac:.1%}', fontsize=7.5)
ax.text(8, ax.get_ylim()[1] * 0.55, '过短片段：\n扩增优势但\n被筛除', fontsize=7.5, color='0.3')
ax.text(2500, ax.get_ylim()[1] * 0.55, '过长片段：\n扩增效率低\n被筛除', fontsize=7.5, color='0.3')
fig.tight_layout(); save(fig, 'f2_9')

# ---------------------------------------------------------------- 图 2.10 测序平台空间偏倚（示意）
rng = np.random.default_rng(11)
fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.5))
yy, xx = np.mgrid[0:40, 0:12]
edge = 1 - 0.12 * (np.abs(xx - 5.5) / 5.5) ** 2 - 0.05 * (np.abs(yy - 19.5) / 19.5) ** 2
axs[0].imshow(edge + rng.normal(0, 0.01, edge.shape), cmap='Greys_r', vmin=0.8, vmax=1.02, aspect='auto')
axs[0].set_title('（a）流动槽：中央—边缘梯度', fontsize=9, loc='left')
dens = 1 + 0.06 * np.sin(xx / 2.0) * np.cos(yy / 6.0) + rng.normal(0, 0.03, edge.shape)
dens[rng.random(edge.shape) < 0.08] = 0.8
axs[1].imshow(dens, cmap='Greys_r', vmin=0.8, vmax=1.1, aspect='auto')
axs[1].set_title('（b）纳米阵列：局部装载密度波动', fontsize=9, loc='left')
for a in axs:
    a.set_xticks([]); a.set_yticks([])
    for s in a.spines.values(): s.set_visible(True)
fig.text(0.5, -0.03, '灰度为相对覆盖度（示意）', ha='center', fontsize=7.5, color='0.35')
fig.tight_layout(); save(fig, 'f2_10')

# ---------------------------------------------------------------- 图 2.11 变异检测流程
fig, ax = canvas(6.3, 2.3)
st = [('读段比对', 'BAM'), ('过滤', 'MAPQ、碱基质量、去重'), ('Pileup 堆叠', '逐位点汇总读段'), ('似然计算', '$P(D\\mid G)$'), ('后验与输出', 'GL / GP（VCF）')]
bs = []
for i, (t, o) in enumerate(st):
    x = 0.8 + i * 12.5
    bs.append(box(ax, x, 10, 10.5, 7, t, F2 if i >= 3 else F1, fs=8.5, bold=True))
    ax.text(x + 5.25, 7, o, ha='center', fontsize=7.6, color='0.3')
for p, q in zip(bs[:-1], bs[1:]): arr(ax, R(p), L(q))
save(fig, 'f2_11')

# ---------------------------------------------------------------- 图 2.12 1× 下的观测分布（精确计算）
e = 0.01
def obs_probs(g, lam=1.0, kmax=30):
    pa = [e, 0.5, 1 - e][g]; out = np.zeros(4)   # 无读段 / 仅参考 / 仅替代 / 两者均有
    for k in range(kmax):
        pk = poisson.pmf(k, lam)
        if k == 0: out[0] += pk; continue
        out[1] += pk * (1 - pa) ** k; out[2] += pk * pa ** k; out[3] += pk * (1 - (1 - pa) ** k - pa ** k)
    return out
P = np.array([obs_probs(g) for g in range(3)])
fig, ax = plt.subplots(figsize=(5.0, 3.0))
labs = ['无读段', '仅参考等位基因', '仅替代等位基因', '两种等位基因']
cols_ = ['white', '0.75', '0.4', '0.05']
x = np.arange(3); w = 0.2
for j in range(4):
    ax.bar(x + (j - 1.5) * w, P[:, j], width=w, color=cols_[j], edgecolor='0.2', lw=0.6, label=labs[j])
    for xi, v in zip(x, P[:, j]):
        if v > 0.02: ax.text(xi + (j - 1.5) * w, v + 0.01, f'{v:.2f}', ha='center', fontsize=6.5)
ax.set_xticks(x); ax.set_xticklabels(['真实 AA', '真实 Aa', '真实 aa']); ax.set_ylabel('概率')
ax.legend(fontsize=7, ncol=2, loc='upper center'); ax.set_ylim(0, 0.75)
fig.tight_layout(); save(fig, 'f2_12')
print('Aa observed as single allele type:', P[1, 1] + P[1, 2], 'given reads:', (P[1, 1] + P[1, 2]) / (1 - P[1, 0]))
print('done')
