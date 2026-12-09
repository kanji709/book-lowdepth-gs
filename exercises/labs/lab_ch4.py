"""第四章上机题（4.8、4.9）与计算题 4.5：GRM 三种构建方式与压缩程度。运行：python3 exercises/labs/lab_ch4.py"""
import os, sys
import numpy as np
from _common import res, imp, ROOT

print('4.5 3 个体 × 3 位点的 VanRaden GRM')
X = np.array([[0, 1, 2], [1, 1, 0], [2, 0, 1]], float)
p = np.array([0.5, 0.4, 0.5])
Z = (X - 2 * p) / np.sqrt(2 * p * (1 - p))
print(np.round(Z @ Z.T / X.shape[1], 4))

print('4.8 期望剂量 GRM 的压缩：c（硬判检出率均值）、对角元均值/c、非对角元回归系数/c²')
for r in res['grm']:
    if r['method'] == '期望剂量':
        d = float(r['depth']); c = imp(d, '硬判', 'callrate')
        print(f"   {d}×: c = {c:.3f}  对角元均值 = {r['diag_mean']:.3f} (/c = {r['diag_mean'] / c:.2f})  "
              f"回归系数 = {r['off_slope']:.4f} (/c² = {r['off_slope'] / c ** 2:.2f})")

print('4.9 表 4.3 示例数据的三种 GRM（计算函数见 figures/worked_examples.py d2）')
sys.path.insert(0, os.path.join(ROOT, 'figures'))
import worked_examples as w  # noqa: E402
r = w.d2()
for k, name in (('Gh', '硬判'), ('Gd', '期望剂量'), ('Gk', '深度校正（KGD 式）')):
    print(f'   {name}：\n', np.round(r[k], 3))
