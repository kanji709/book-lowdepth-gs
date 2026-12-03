"""用法（仓库根目录）：python3 tools/xpunct.py [apply] [skip=段号,…]
跨 w:t 边界的中文语境半角标点 → 全角（同一 run 内的情形用 punct.py）。默认只列出；加 apply 写回。
只改 w:t（不碰 OMML 的 m:t），跳过已删除文字与参考文献条目。"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack
import docx
from docx.oxml.ns import qn
CJK = re.compile(r'[一-鿿，。；：、“”（）]')
MAP = {',': '，', ';': '；', ':': '：', '?': '？', '(': '（', ')': '）'}
skip = set()
for a in sys.argv[1:]:
    if a.startswith('skip='):
        skip = {int(x) for x in a[5:].split(',') if x}
tmp = '/tmp/w_xpunct.docx'
pack('manuscript', tmp)
d = docx.Document(tmp)
n = 0
for i, p in enumerate(d.paragraphs):
    if i in skip:
        continue
    if re.match(r'\s*(\[\d+\]|[A-Z][A-Za-z\-]+ [A-Z]{1,3}[ ,])', p.text):
        continue
    ts = [t for t in p._p.iter(qn('w:t'))
          if t.text and not any(a.tag == qn('w:del') for a in t.iterancestors())]
    s = ''.join(t.text for t in ts)
    # 含 OMML 的段：括号的另一半可能在公式里（m:t），改一半会造成全角/半角不配对，故不改括号
    has_math = bool(p._p.xpath('.//m:oMath'))
    pos = []
    for k, t in enumerate(ts):
        for j in range(len(t.text)):
            pos.append((k, j))
    hits = []
    for g, ch in enumerate(s):
        if ch not in MAP or (has_math and ch in '()'):
            continue
        k, j = pos[g]
        L = len(ts[k].text)
        if not (j == 0 or j == L - 1):
            continue
        prev = s[g - 1] if g > 0 else ''
        nxt = s[g + 1] if g + 1 < len(s) else ''
        if ch == '(' and not CJK.match(prev):
            continue
        if ch == ')' and not CJK.match(nxt):
            continue
        if ch in ',;:?' and not (CJK.match(prev) or CJK.match(nxt)):
            continue
        hits.append((g, k, j, ch))
    for g, k, j, ch in hits:
        n += 1
        print('[%d] %s …%s【%s】%s…' % (i, ch, s[max(0, g - 15):g], ch, s[g + 1:g + 16]))
        if 'apply' in sys.argv:
            t = ts[k]
            t.text = t.text[:j] + MAP[ch] + t.text[j + 1:]
print('候选数', n)
if 'apply' in sys.argv:
    d.save(tmp)
    unpack(tmp, 'manuscript')
