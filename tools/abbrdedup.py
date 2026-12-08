"""第13条：同一章内缩略语的重复完整定义“中文（English, ABBR）”精简为“中文（ABBR）”。
每章正文保留第一次完整定义（跳过“学习目标”至“关键术语”段）；前言、附录不处理。
python3 tools/abbrdedup.py [--gloss] [--apply]   只改单个 w:t 内完整出现的定义。
--gloss：改为处理只有英文注释的“中文（English term）”，同章第一次以后的英文注释删去（不处理全大写缩写如“（GBLUP）”）。"""
import re, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack
import docx
from docx.oxml.ns import qn

PAT = re.compile(r'（([A-Z][A-Za-z\- ]+?),\s*([A-Za-z]{2,8})）')
GLOSS = '--gloss' in sys.argv
if GLOSS:
    PAT = re.compile(r'(?<=[\u4e00-\u9fff])（(([A-Za-z][A-Za-z\- ]{3,50})）)')
CH = re.compile(r'^\s*第[一二三四五六]章\s')
HEADS = (48, 383, 828, 1013, 1190, 1542)  # 各章标题段（段号变动时须更新）
tmp = os.path.join(tempfile.gettempdir(), 'work_abbr.docx')
pack('manuscript', tmp)
d = docx.Document(tmp)
chap, skip, seen, changes = None, False, set(), []
for i, p in enumerate(d.paragraphs):
    txt = ''.join(t.text or '' for t in p._p.iter(qn('w:t')))
    if i in HEADS:
        assert CH.match(txt), (i, txt)
        chap = txt.split()[0]; seen = set()
    if txt.startswith('附录一'):
        chap = None
    if chap is None:
        continue
    if txt.strip() == '学习目标':
        skip = True
    if skip:
        if txt.startswith('关键术语'):
            skip = False
        continue
    for t in p._p.iter(qn('w:t')):
        if not t.text:
            continue
        def f(m):
            k = m.group(2)
            if GLOSS:
                if re.fullmatch(r'[a-z]*[A-Z]{2,}[A-Za-z]*', k):
                    return m.group(0)
                k = k.lower()
                if k in ('accuracy', 'predictive ability'):  # 段 1418 有意对照定义，保留
                    return m.group(0)
            if k in seen:
                changes.append((i, chap, m.group(0)))
                return '' if GLOSS else '（' + k + '）'
            seen.add(k)
            return m.group(0)
        t.text = PAT.sub(f, t.text)
for c in changes:
    print(*c)
print('total', len(changes))
if '--apply' in sys.argv:
    d.save(tmp); unpack(tmp, 'manuscript'); print('applied')
