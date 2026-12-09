"""只重绘 模拟案例_SimGBS/fig_ch12.py 中的指定图（不重跑其余图）。

用法：python3 figures/render_ch12_subset.py 输出目录 1.7 1.8 ...
做法：执行 fig_ch12.py 的公共部分（第一个“# ----”分隔线之前），再执行标题行含“图 X.Y”的代码块。
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '模拟案例_SimGBS', 'fig_ch12.py')


def main():
    out, wanted = sys.argv[1], sys.argv[2:]
    src = open(SRC, encoding='utf-8').read()
    parts = re.split(r'\n(?=# -{20,})', src)
    blocks = [b for b in parts[1:] if any('图 %s ' % w in b.split('\n')[0] for w in wanted)]
    print('重绘：', [b.split('\n')[0].strip('# -') for b in blocks])
    sys.argv = ['fig_ch12.py', out, os.path.join(HERE, '..', '模拟案例_SimGBS')]
    g = {'__name__': '__main__'}
    exec(compile(parts[0], SRC, 'exec'), g)
    for b in blocks:
        exec(compile(b, SRC, 'exec'), g)


if __name__ == '__main__':
    main()
