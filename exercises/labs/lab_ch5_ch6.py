"""第五、六章上机题（5.8、5.9、6.7）及第五章 GBLUP 小算例与预算算术。运行：python3 exercises/labs/lab_ch5_ch6.py"""
import math
import numpy as np
from _common import res, gs, DEPTHS

h = math.sqrt(0.3)
rt, rd, rh = gs('true', None), gs(1.0, '期望剂量'), gs(1.0, 'LD填充')
print(f'5.8 准确度 → 预期预测能力 r·√h²（h² = 0.3）：真实基因型 {rt * h:.4f}；1× 期望剂量 {rd * h:.4f}；1× HMM 填充 {rh * h:.4f}')
print(f'    预测能力 0.45 对应的准确度 ≈ 0.45/√0.3 = {0.45 / h:.4f}')

print('5.9 固定预算（1,500 个相对成本单位，成本 1 + 0.5d）下的训练群规模与准确度')
b = res['budget']
for x in b:
    print(f"   {x['depth']}×: 成本 {1 + 0.5 * float(x['depth']):.2f}  n = {x['n_train']}  准确度 {x['acc']:.3f} ± {x['acc_sd']:.3f}")
print(f"   最优与最差之差 {b[0]['acc'] - b[-1]['acc']:.3f}；0.5× 与 1× 之差 {b[0]['acc'] - b[1]['acc']:.4f}")

print('6.7 各深度准确度与真实基因型之比（期望剂量 / HMM 填充）')
for d in DEPTHS:
    print(f'   {d}×: {gs(d, "期望剂量") / rt:.3f}  {gs(d, "LD填充") / rt:.3f}')

print('第五章表 5.1：4 个体 GBLUP 小算例（示例 G，h² = 0.3）')
G = np.array([[1.00, 0.45, 0.20, 0.50], [0.45, 1.05, 0.15, 0.40], [0.20, 0.15, 0.95, 0.10], [0.50, 0.40, 0.10, 1.00]])
y = np.array([4.2, 3.6, 2.8]); lam = 0.7 / 0.3
X = np.ones((3, 1)); Z = np.zeros((3, 4)); Z[[0, 1, 2], [0, 1, 2]] = 1
C = np.block([[X.T @ X, X.T @ Z], [Z.T @ X, Z.T @ Z + lam * np.linalg.inv(G)]])
sol = np.linalg.solve(C, np.concatenate([X.T @ y, Z.T @ y]))
print(f'   μ̂ = {sol[0]:.3f}  û = {np.round(sol[1:], 3)}')
