"""给已有的无题表格补表题：在第 K 个表格（全书 w:tbl 顺序，从 0 起）正上方插入表题段。
用法: python3 tools/addcaption.py 表序号K "表 5.8 表题"
表题段格式复制自书稿第一个表题（“表 2.1 ……”，只保留第一个 run 的格式）。
只插入，不改编号；插入后如需顺延后续表号，用 tools/renum.py。
可选：python3 tools/addcaption.py list   列出所有表格及其前一段文字。"""
import copy, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

CAP = re.compile(r"^表\s*\d+[.．]\d+\s")


def txt(e):
    return ''.join(t.text or '' for t in e.iter(qn('w:t'))
                   if not any(a.tag == qn('w:del') for a in t.iterancestors()))


fd, tmp = tempfile.mkstemp(suffix='.docx'); os.close(fd)
pack('manuscript', tmp)
d = docx.Document(tmp)
tbls = list(d.element.body.iter(qn('w:tbl')))

if sys.argv[1] == 'list':
    for k, t in enumerate(tbls):
        prev = t.getprevious()
        print(k, '|', txt(prev)[:40] if prev is not None else '', '|', txt(next(t.iter(qn('w:tr'))))[:40])
    sys.exit()

k, caption = int(sys.argv[1]), sys.argv[2]
assert CAP.match(caption), '表题须以“表 X.Y ”开头'
tpl = next(p._p for p in d.paragraphs if CAP.match(p.text) and len(p.text) < 80
           and not p._p.findall('.//' + qn('w:ins')))
new = copy.deepcopy(tpl)
runs = new.findall(qn('w:r'))
for r in runs[1:]:
    new.remove(r)
for child in list(runs[0]):
    if child.tag != qn('w:rPr'):
        runs[0].remove(child)
t = docx.oxml.OxmlElement('w:t'); t.text = caption
t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
runs[0].append(t)
for e in list(new):   # 去掉书签等非 pPr/run 元素
    if e.tag not in (qn('w:pPr'), qn('w:r')):
        new.remove(e)
tbls[k].addprevious(new)
d.save(tmp)
unpack(tmp, 'manuscript')
print('inserted before table', k, ':', caption)
