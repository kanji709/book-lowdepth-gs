"""评审意见中“引号内原句”在现稿中是否仍存在（只报告，不修改）。

用法：python3 tools/quotecheck.py [最短字数，默认 5]
现稿文字 = 全部正文段落 + 表格单元格（含修订插入，不含删除），并去掉【】注记。
输出：评审意见行号、引文、命中段号（表格记为 T表序）。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paras import load, ptext  # noqa: E402

MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 5
NOTE = re.compile(r'【[^】]*】')


def clean(s):
    return NOTE.sub('', s.replace('⟦', '').replace('⟧', ''))


def main():
    doc, path = load()
    os.remove(path)
    units = [(str(i), clean(ptext(p))) for i, p in enumerate(doc.paragraphs)]
    for k, t in enumerate(doc.tables):
        s = ''.join(ptext(p) for row in t.rows for c in row.cells for p in c.paragraphs)
        units.append(('T%d' % k, clean(s)))
    lines = open('评审意见汇总.md', encoding='utf-8').read().split('\n')
    seen = set()
    for ln, line in enumerate(lines, 1):
        for q in re.findall(r'[“"]([^”"]{%d,60})[”"]' % MIN, line):
            if q in seen:
                continue
            seen.add(q)
            hits = [u for u, s in units if q in s]
            if hits:
                print(ln, '“%s”' % q, ','.join(hits[:8]) + (' …' if len(hits) > 8 else ''))


if __name__ == '__main__':
    main()
