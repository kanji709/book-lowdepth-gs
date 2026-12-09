"""列出段末缺句末标点的正文段落（只报告，不修改）。

用法：python3 tools/endscan.py
跳过标题、图题/表题、短段（<25 字）与参考文献条目；段末为公式的标 MATH。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paras import load, ptext  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

M, MP, T = qn('m:oMath'), qn('m:oMathPara'), qn('w:t')
END = '。；：！？）)】」”.;:?!'


def main():
    doc, path = load()
    os.remove(path)
    for i, p in enumerate(doc.paragraphs):
        st = p.style.name if p.style is not None else ''
        if 'Heading' in st or '标题' in st or 'toc' in st.lower() or 'Caption' in st:
            continue
        t = ptext(p).replace('⟦', '').replace('⟧', '').rstrip()
        if len(t) < 25 or t[-1] in END:
            continue
        if re.search(r'\[[JMDCRZ]\]|\d{4}[,，]|pp?\.|doi|http', t[-80:]):
            continue
        els = [e for e in p._p.iter() if e.tag in (M, MP, T)]
        endsmath = bool(els) and any(a.tag in (M, MP) for a in [els[-1], *els[-1].iterancestors()])
        print(i, st, 'MATH' if endsmath else '', repr(t[-60:]))


if __name__ == '__main__':
    main()
