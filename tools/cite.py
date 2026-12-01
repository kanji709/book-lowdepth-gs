"""在段落末尾追加图/表引用短语（新增一个 run，沿用该段最后一个文字 run 的格式）。
用法：python3 tools/cite.py 段号 "（见图 1.2）" [段号 "文字" ...]
注意：段号取当前稿；追加不改变段数，可一次给多组。"""
import copy, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402

fd, path = tempfile.mkstemp(suffix=".docx"); os.close(fd)
pack("manuscript", path)
d = docx.Document(path)
P = d.paragraphs
a = sys.argv[1:]
for i in range(0, len(a), 2):
    n, txt = int(a[i]), a[i + 1]
    p = P[n]._p
    runs = [r for r in p.iter(qn("w:r")) if r.find(qn("w:t")) is not None
            and not any(x.tag == qn("w:del") for x in r.iterancestors())]
    if not runs:
        print("NO RUN", n); continue
    last = runs[-1]
    new = copy.deepcopy(last)
    for ch in list(new):
        if ch.tag != qn("w:rPr"):
            new.remove(ch)
    rp = new.find(qn("w:rPr"))
    if rp is not None:
        for x in rp.findall(qn("w:ins")) + rp.findall(qn("w:del")):
            rp.remove(x)
    t = OxmlElement("w:t"); t.text = txt
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    new.append(t)
    last.addnext(new)
    print("ok", n, txt)
d.save(path)
unpack(path, "manuscript")
os.remove(path)
