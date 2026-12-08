"""中文语境半角标点→全角；深度 x→×。用法：python3 tools/punct.py [apply]（默认只统计）"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack
import docx
from docx.oxml.ns import qn
CJK = r'[一-鿿]'
tmp = '/tmp/w_punct.docx'
pack('manuscript', tmp)
d = docx.Document(tmp)
rules = [
    (re.compile(r'(?<=%s),|,(?=%s)' % (CJK, CJK)), '，'),
    (re.compile(r'(?<=%s);|;(?=%s)' % (CJK, CJK)), '；'),
    (re.compile(r'(?<=%s):|:(?=%s)' % (CJK, CJK)), '：'),
    (re.compile(r'(?<=%s)\?|\?(?=%s)' % (CJK, CJK)), '？'),
    (re.compile(r'(?<=%s)\(|\((?=%s)' % (CJK, CJK)), '（'),
    (re.compile(r'(?<=%s)\)|\)(?=%s)' % (CJK, CJK)), '）'),
    (re.compile(r'(?<=\d)x(?![A-Za-z0-9])'), '×'),
]
n = 0
for p in d.paragraphs:
    if re.match(r'\s*(\[\d+\]|[A-Z][A-Za-z\-]+ [A-Z]{1,3}[ ,])', p.text):  # 参考文献条目
        continue
    for t in p._p.iter(qn('w:t')):
        if not t.text:
            continue
        o = t.text
        for rx, rep in rules:
            t.text = rx.sub(rep, t.text)
        if t.text != o:
            n += 1
            print('  ', repr(o[:80]), '->', repr(t.text[:80]))
print('改动 w:t 数:', n)
if len(sys.argv) > 1 and sys.argv[1] == 'apply':
    d.save(tmp)
    unpack(tmp, 'manuscript')
