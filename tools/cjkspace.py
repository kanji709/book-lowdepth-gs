"""第13条：查找/删除中文字符或全角标点之间多余的半角空格（只在同一 w:t 内删；公式两侧不算）。
python3 tools/cjkspace.py [--apply] [起 止]"""
import re, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack
import docx
from docx.oxml.ns import qn

C = '一-鿿，。、；：（）“”！？《》'
PAT = re.compile('(?<=[' + C + ']) +(?=[' + C + '])')
args = [a for a in sys.argv[1:] if a != '--apply']
lo, hi = (int(args[0]), int(args[1])) if len(args) == 2 else (0, 10 ** 9)
tmp = os.path.join(tempfile.gettempdir(), 'work_cjk.docx')
pack('manuscript', tmp)
d = docx.Document(tmp)
SKIP = re.compile(r'^\s*(第[一二三四五六七八]节|第[一二三四五六]章|[一二三四五六七八九十]、|附录|康杰|后 +记)')
n = 0
for i, p in enumerate(d.paragraphs):
    if not lo <= i <= hi:
        continue
    seq = []  # (w:t element or None for math)
    for el in p._p.iter():
        if el.tag == qn('w:t'):
            seq.append(el)
        elif el.tag == qn('m:oMath'):
            seq.append(None)
    full = ''.join('\x00' if e is None else (e.text or '') for e in seq)
    if SKIP.match(full.replace('\x00', '')):
        continue
    for e in seq:
        if e is None or not e.text:
            continue
        for m in PAT.finditer(e.text):
            n += 1
            s = e.text
            print(i, repr(s[max(0, m.start() - 12):m.end() + 12]))
        if '--apply' in sys.argv:
            e.text = PAT.sub('', e.text)
print('total', n)
if '--apply' in sys.argv:
    d.save(tmp); unpack(tmp, 'manuscript'); print('applied')
