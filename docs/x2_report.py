"""生成 docs/补充模拟报告.md 的数据部分（X1 复现性判定 + X2 各表）。
用法：python3 docs/x2_report.py  → 打印 Markdown 到 stdout（由 docs/x2_build.py 拼入报告）。
数据：模拟案例_SimGBS/results.json（原 0.5×–16×）与 模拟案例_SimGBS/extra/results_extra.json（0.1×、0.25×、θ、repro）。"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, '..', '模拟案例_SimGBS')
O = json.load(open(os.path.join(SIM, 'results.json'), encoding='utf8'))
E = json.load(open(os.path.join(SIM, 'extra', 'results_extra.json'), encoding='utf8'))
DEPS = [0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0]
NEW = {0.1, 0.25}
METH = ['硬判', '期望剂量', '深度校正GRM', 'LD填充']
MLAB = {'硬判': '硬判', '期望剂量': '期望剂量', '深度校正GRM': '深度校正 GRM', 'LD填充': 'HMM 填充'}


def src(d):
    return E if float(d) in NEW else O


def dl(d):
    s = ('%g' % d) + '×'
    return s + '*' if d in NEW else s


def f(x, n=3):
    return ('%.' + str(n) + 'f') % x


out = []
P = out.append

# ---------------- X1
r = E['repro']
mdb = max(abs(a[k] - b[k]) for a, b in zip(r['baselines_orig'], r['baselines_new']) for k in ('acc', 'acc_sd', 'h2', 'slope'))
mdd = max(max(abs(x['callrate_new'] - x['callrate_orig']), abs(x['mean_depth_new'] - x['mean_depth_orig'])) for x in r['depth_check'])
same_meta = all(E['meta'][k] == O['meta'][k] for k in O['meta'] if k != 'theta')
ok = mdb < 1e-6 and mdd < 1e-6 and same_meta and len(r['depth_check']) == 12
P('## 一、复现性判定（X1）\n')
P('**结论：%s。**\n' % ('已完全复现（逐位一致）' if ok else '未能复现 ⚠'))
P('- 群体参数（meta，除 θ 外全部字段）：%s。M = %d，片段数 %d，平均 MAF %.10f，各染色体 SNP 数 %s，LD 分段 r² 逐位相同。'
  % ('与 results.json 完全相同' if same_meta else '与 results.json 不同', E['meta']['M'], E['meta']['n_frag'], E['meta']['mean_maf'], E['meta']['chr_snps']))
P('- 基准准确度（真实基因型、10%% 低密度标记）的 acc、acc_sd、h2、slope：新旧最大绝对差 %.1e。' % mdb)
P('- 原六个深度 × 两个重复（共 %d 对）的检出率与平均深度：新旧最大绝对差 %.1e。\n' % (len(r['depth_check']), mdd))
P('| 项目 | 原 results.json | 本次重跑 |\n|---|---|---|')
for a, b in zip(r['baselines_orig'], r['baselines_new']):
    P('| %s：准确度 / h² / 回归系数 | %s / %s / %s | %s / %s / %s |' % (a['method'], f(a['acc'], 4), f(a['h2'], 2), f(a['slope'], 4), f(b['acc'], 4), f(b['h2'], 2), f(b['slope'], 4)))
for x in r['depth_check']:
    P('| %g× 重复 %d：检出率 / 平均深度 | %.6f / %.6f | %.6f / %.6f |' % (x['depth'], x['rep'], x['callrate_orig'], x['mean_depth_orig'], x['callrate_new'], x['mean_depth_new']))
P('')
P('因此 0.1× 与 0.25× 的结果来自与书中模拟**同一群体、同一参考面板、同一表型重复**，可以与 results.json 直接并列比较。'
  '说明：SimGBS 0.1.8 的 `sampleReadDepth` 在 0.1× 时会抽到期望深度恰为 0 的片段而报错（NegativeBinomial 的 r = 0），'
  '`extra/run_simgbs_extra.jl` 对 0.1× 与 0.25× 两个新深度使用了该函数的逐字副本，仅把“期望深度为 0 时读段数为 0”（负二项 r → 0 的极限）一处改动；'
  '原六个深度仍用原函数（上表逐位一致即为证明）。\n')

# ---------------- X2 表
P('## 二、结果表（X2）\n')
P('带 * 的深度（0.1×、0.25×）为本次补充模拟；其余取自原 results.json。HMM 填充只在重复 1 上运行；硬判与期望剂量的填充指标为两个重复的平均。\n')

P('### 表 A　填充精度（位点平均 r² / 一致率）\n')
P('| 深度 | 检出率 | 硬判 r² | 期望剂量 r² | HMM 填充 r² | 硬判一致率 | 期望剂量一致率 | HMM 填充一致率 |\n|---|---|---|---|---|---|---|---|')
for d in DEPS:
    rows = [x for x in src(d)['imp'] if float(x['depth']) == d]
    def m(meth, key):
        v = [x[key] for x in rows if x['method'] == meth]
        return float(np.mean(v))
    P('| %s | %s | %s | %s | %s | %s | %s | %s |' % (dl(d), f(m('硬判', 'callrate'), 3), f(m('硬判', 'r2')), f(m('期望剂量', 'r2')), f(m('LD填充', 'r2')),
                                                    f(m('硬判', 'concord')), f(m('期望剂量', 'concord')), f(m('LD填充', 'concord'))))
P('')

P('### 表 B　GRM 与真实 GRM 的比较（对角元均值 / 非对角元回归系数）\n')
P('真实 GRM：对角元均值 %s，非对角元回归系数 1。\n' % f(O['grm'][0]['diag_mean']))
P('| 深度 | ' + ' | '.join('%s 对角 / 斜率' % MLAB[mm] for mm in METH) + ' |\n|---|---|---|---|---|')
for d in DEPS:
    rows = {x['method']: x for x in src(d)['grm'] if x['depth'] not in ('true',) and float(x['depth']) == d}
    P('| %s | ' % dl(d) + ' | '.join('%s / %s' % (f(rows[mm]['diag_mean']), f(rows[mm]['off_slope'], 4)) for mm in METH) + ' |')
P('')
mins = {d: {x['method']: x['min_eig'] for x in E['grm'] if x['depth'] != 'true' and float(x['depth']) == d} for d in (0.1, 0.25)}
P('补充：深度校正 GRM 的最小特征值在 0.1× 为 %.1f、0.25× 为 %.1f（强烈非正定）；HMM 填充 GRM 的非对角元与真实值相关系数在 0.1× 为 %s、0.25× 为 %s（0.5× 为 %s）。\n'
  % (mins[0.1]['深度校正GRM'], mins[0.25]['深度校正GRM'],
     f([x for x in E['grm'] if x['depth'] == 0.1 and x['method'] == 'LD填充'][0]['off_cor']),
     f([x for x in E['grm'] if x['depth'] == 0.25 and x['method'] == 'LD填充'][0]['off_cor']),
     f([x for x in O['grm'] if x['depth'] == 0.5 and x['method'] == 'LD填充'][0]['off_cor'])))

P('### 表 C　GBLUP 预测准确度（均值 ± 5 次表型重复的标准差）、REML 名义遗传力、回归系数\n')
b = {x['method']: x for x in O['gs'] if x['depth'] in ('true', 'chip10')}
P('基准：真实基因型 %s ± %s（h² %s），10%% 低密度标记 %s ± %s。真值 h² = 0.30。\n' % (f(b['真实基因型']['acc']), f(b['真实基因型']['acc_sd']), f(b['真实基因型']['h2'], 2),
                                                                         f(b['低密度标记(10%)']['acc']), f(b['低密度标记(10%)']['acc_sd'])))
P('| 深度 | 方法 | 准确度 | h² | 回归系数 |\n|---|---|---|---|---|')
for d in DEPS:
    for mm in METH:
        x = [y for y in src(d)['gs'] if y['depth'] not in ('true', 'chip10') and float(y['depth']) == d and y['method'] == mm][0]
        P('| %s | %s | %s ± %s | %s | %s |' % (dl(d), MLAB[mm], f(x['acc']), f(x['acc_sd']), f(x['h2']), f(x['slope'])))
P('')

P('### 表 D　固定预算（预算 1,500，每样本成本 = 1 + 0.5d，HMM 填充 GRM）\n')
P('| 深度 | 每样本成本 | 训练群体 n | 准确度 ± 标准差 |\n|---|---|---|---|')
BUD = sorted(E['budget'] + O['budget'], key=lambda x: x['depth'])
for x in BUD:
    P('| %s | %s | %d | %s ± %s |' % (dl(x['depth']), f(x['cost_per_sample'], 3), x['n_train'], f(x['acc']), f(x['acc_sd'])))
P('')
P('标准差为 5 次重复（表型重复 b 与训练子集种子 SEED+500+b 一一对应，各深度共用同一组种子）的总体标准差（np.std，ddof = 0）。'
  '由于各深度使用同一组表型与种子，重复间是配对的，但 results 文件只保存了均值与标准差，未保存逐次结果，无法做配对检验。\n')

# ---------------- θ
P('### 表 E　θ 敏感性（参考单倍型 HMM 填充，重复 1）\n')
P('“独立个体”为 G0 中不在参考面板内、也不参与填充精度评估的 320 个体；“目标群前 200”为被评估的目标群体前 200 个体（与书中原先调参的做法相同）。\n')
TH = E['theta']
sets = []
for x in TH:
    if x['set'] not in sets:
        sets.append(x['set'])
thetas = sorted({x['theta'] for x in TH})
for dep in (0.5, 1.0):
    P('**%g×**\n' % dep)
    P('| θ | ' + ' | '.join('%s r² | %s 一致率' % (s.replace('(G0非参考,n=320)', ''), s.replace('(G0非参考,n=320)', '')) for s in sets) + ' |')
    P('|---|' + '---|---|' * len(sets))
    for th in thetas:
        cells = []
        for s in sets:
            x = [y for y in TH if y['depth'] == dep and y['theta'] == th and y['set'] == s][0]
            cells += [f(x['r2'], 4), f(x['concord'], 4)]
        P('| %g | ' % th + ' | '.join(cells) + ' |')
    P('')
P('| 深度 | 集合 | 最佳 θ（按 r²） | 最佳 r² | θ = 25 的 r² | 差值 | 最佳 θ（按一致率） |\n|---|---|---|---|---|---|---|')
for dep in (0.5, 1.0):
    for s in sets:
        rows = [y for y in TH if y['depth'] == dep and y['set'] == s]
        bst = max(rows, key=lambda y: y['r2']); bc = max(rows, key=lambda y: y['concord'])
        t25 = [y for y in rows if y['theta'] == 25][0]
        P('| %g× | %s | %g | %s | %s | %s | %g |' % (dep, s, bst['theta'], f(bst['r2'], 4), f(t25['r2'], 4), '%.4f' % (t25['r2'] - bst['r2']), bc['theta']))
P('')
HEAD = ('# 补充模拟报告：0.1×、0.25× 深度与 θ 敏感性\n\n'
        '本文件由 `docs/x2_report.py` 生成（数据表部分）；第三节“讨论”为手写，保存在 `docs/x2_discussion.md`，生成时拼接。'
        '流水线：`模拟案例_SimGBS/extra/run_extra.sh`（SimGBS 0.1.8，原脚本与种子，追加 0.1×、0.25×）；'
        '分析：`extra/analysis_extra.py`（THETA = 25）；结果：`extra/results_extra.json`；日志：`extra/run_extra.log`（2026-12-04 00:29–00:34）。\n')
disc = os.path.join(HERE, 'x2_discussion.md')
body = HEAD + '\n' + '\n'.join(out) + ('\n' + open(disc, encoding='utf8').read() if os.path.exists(disc) else '')
open(os.path.join(HERE, '补充模拟报告.md'), 'w', encoding='utf8').write(body)
print('written', len(body))
