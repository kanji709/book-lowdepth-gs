"""第三章上机题（3.8、3.9）：检出率、填充精度与参考面板规模。运行：python3 exercises/labs/lab_ch3.py"""
from _common import res, imp, DEPTHS

print('3.8 各深度剂量 r²：期望剂量（无 LD）与参考单倍型 HMM 填充，及二者之差')
for d in DEPTHS:
    a, b = imp(d, '期望剂量', 'r2'), imp(d, 'LD填充', 'r2')
    print(f'   {d}×: 期望剂量 {a:.3f}  HMM 填充 {b:.3f}  差 {b - a:.3f}  （期望剂量一致率 {imp(d, "期望剂量", "concord"):.3f}）')

print('3.9 参考面板规模与 HMM 填充 r²（1×）')
prev = None
for x in res['refsize']:
    gain = '' if prev is None else f'  增量 {x["r2"] - prev:.3f}'
    print(f"   面板 {x['n_ref']} 个体：r² = {x['r2']:.3f}{gain}")
    prev = x['r2']
