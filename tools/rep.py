"""run 级替换：python3 tools/rep.py 段号 旧文本 新文本 [段号 旧 新 ...]
旧文本须在单个 run 内；保留公式/域/图片。"""
import sys, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402

tmp = os.path.join(tempfile.gettempdir(), "work_rep.docx")
pack("manuscript", tmp)
d = docx.Document(tmp)
P = d.paragraphs
a = sys.argv[1:]
for i in range(0, len(a), 3):
    n, old, new = int(a[i]), a[i + 1], a[i + 2]
    from docx.text.run import Run
    from docx.oxml.ns import qn
    runs = [Run(e, P[n]) for e in P[n]._p.iter(qn("w:r"))
            if not any(a.tag == qn("w:del") for a in e.iterancestors())]
    for r in runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            print("ok", n)
            break
    else:
        print("MISS", n, old[:30])
d.save(tmp)
unpack(tmp, "manuscript")
