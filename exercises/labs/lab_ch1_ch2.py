"""第一、二章上机题（1.7、2.8、2.9）。运行：python3 exercises/labs/lab_ch1_ch2.py"""
import math
import numpy as np
from _common import res, DEPTHS

print('1.7 泊松假设下至少有一条读段的位点比例 1 − e^(−d)：')
for d in (0.1, 0.25, 0.5, 1, 2, 4):
    print(f'   d = {d}×: {1 - math.exp(-d):.4f}')

print('2.8 硬判基因型的位点检出率与泊松期望：')
for d in DEPTHS:
    cr = np.mean([x['callrate'] for x in res['imp'] if x['method'] == '硬判' and x['depth'] == d])
    print(f'   {d}×: 检出率 = {cr:.3f}，泊松期望 = {1 - math.exp(-d):.3f}')

print('2.9 杂合位点无读段或只测到一个等位基因的概率 e^(−d) + 2(e^(−d/2) − e^(−d))，d = 3：')
d = 3.0
a, b = math.exp(-d), 2 * (math.exp(-d / 2) - math.exp(-d))
print(f'   公式：无读段 {a:.4f} + 只测到一个等位基因 {b:.4f} = {a + b:.4f}')
rng = np.random.default_rng(1)
k = rng.poisson(d, 2_000_000)
x = rng.binomial(k, 0.5)
print(f'   蒙特卡罗（种子 1，200 万个位点）：{((k == 0) | (x == 0) | (x == k)).mean():.4f}')
