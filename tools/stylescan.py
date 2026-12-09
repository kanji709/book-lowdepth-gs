"""文风与体例残留扫描（只报告，不修改）。

用法：python3 tools/stylescan.py
检查：①“X化、Y化与Z化”三项排比；② 深度单位写作 x（应为 ×）；③“可能0.35”类缺字。
范围：正文段落 + 表格单元格（含修订插入），【】注记内不查。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paras import load, ptext  # noqa: E402

NOTE = re.compile(r'【[^】]*】')
H = r'[一-鿿]'
PATS = {
    'triple': re.compile(H + '{1,4}化、' + H + '{1,4}化(与|和|及)' + H + '{1,4}化'),
    'x': re.compile(r'(?<![A-Za-z_\d])\d+(\.\d+)?\s?x(?![A-Za-z])'),
    'missing': re.compile(r'可能\d'),
}


def main():
    doc, path = load()
    os.remove(path)
    units = [(str(i), ptext(p)) for i, p in enumerate(doc.paragraphs)]
    for k, t in enumerate(doc.tables):
        units.append(('T%d' % k, ' | '.join(ptext(x) for r in t.rows for c in r.cells for x in c.paragraphs)))
    for u, s in units:
        s = NOTE.sub('〔注〕', s.replace('⟦', '').replace('⟧', ''))
        for n, pt in PATS.items():
            for m in pt.finditer(s):
                print(n, u, s[max(0, m.start() - 60):m.end() + 60].replace('\n', ' '))


if __name__ == '__main__':
    main()
