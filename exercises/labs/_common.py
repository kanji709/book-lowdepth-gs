"""上机题公用函数：读取 results.json。只依赖 Python 标准库与 numpy。"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
res = json.load(open(os.path.join(ROOT, '模拟案例_SimGBS', 'results.json'), encoding='utf8'))
DEPTHS = (0.5, 1.0, 2.0, 4.0, 8.0, 16.0)


def imp(depth, method, key):
    """填充结果（res['imp']）中某深度、某方法的指标均值。method 取 '硬判'、'期望剂量'、'LD填充'。"""
    return float(np.mean([x[key] for x in res['imp'] if float(x['depth']) == depth and x['method'] == method]))


def gs(depth, method):
    """GBLUP 预测准确度（res['gs']）；depth 为 'true' 时返回真实基因型的结果。"""
    return next(x['acc'] for x in res['gs'] if str(x['depth']) == str(depth) and (depth == 'true' or x['method'] == method))
