"""检查正文中“中文（ABBR）”“中文（English, ABBR）”的中文名是否与附录三缩略语表一致（只报告）。
python3 tools/abbrname.py"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'docs'))
import t2_terms as T2  # noqa: E402
from paras import load, ptext  # noqa: E402


def main():
    doc, _ = load()
    T = [ptext(p).replace('⟦', '').replace('⟧', '') for p in doc.paragraphs]
    app3 = next(i for i, t in enumerate(T) if t.startswith('附录三'))
    names = {a[0]: a[2] for a in T2.ABBR[1:]}
    for ab, cn in names.items():
        core = re.sub(r'（.*?）', '', cn).strip()
        pat = re.compile(r'([一-鿿–—A-Za-z \-]{0,14})（(?:[^（）]*?[,，]\s*)?' + re.escape(ab) + r'）')
        for i, t in enumerate(T[:app3]):
            for m in pat.finditer(t):
                before = m.group(1).replace(' ', '')
                if core.replace(' ', '') not in before:
                    print(ab, cn, i, '|', t[max(0, m.start() - 4):m.end()])


if __name__ == '__main__':
    main()
