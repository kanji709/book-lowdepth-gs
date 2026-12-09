"""无引文的“研究表明”类论断扫描（只报告，不修改）。

用法：python3 tools/claimscan.py
在正文（前言至第六章，不含参考文献条目与附录四、五）中按句切分，列出含“研究表明/实践表明/
大量研究/普遍认为/一般认为/已被证明/证实”等字样、但本句既无文献引用（作者+年份）、
也无【】注记、也未指向本书模拟或章节的句子。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paras import load, ptext  # noqa: E402

KEY = re.compile(r'研究表明|研究发现|实践表明|实践证明|大量研究|诸多研究|多项研究|普遍认为|一般认为|公认|已被证明|已证明|证实|实证表明|经验表明|文献表明')
CITE = re.compile(r'et al\.|\d{4}[a-z]?[）)；;，,]|（\D{1,20}，\s?\d{4}|【|本书|本章|本节|第[一二三四五六]章|模拟|附录|图 ?\d|表 ?\d')
REF = re.compile(r'\[[JMCDRZ]\]')


def main():
    doc, path = load()
    os.remove(path)
    for i, p in enumerate(doc.paragraphs):
        if i > 1820:
            break
        s = ptext(p).replace('⟦', '').replace('⟧', '')
        if REF.search(s):
            continue
        for sent in re.split(r'(?<=[。！？])', s):
            if KEY.search(sent) and not CITE.search(sent):
                print(i, sent.strip()[:220])


if __name__ == '__main__':
    main()
