"""把被拆开的句子合并回一段：python3 tools/mergepara.py 段号 [段号 ...]
把“段号+1”段的全部内容（run、公式、修订插入等，pPr 除外）移到“段号”段末尾，再删去“段号+1”段。
保留“段号”段的段落格式。两段样式不同、后一段含分节符或分页符时拒绝。
多个段号自动从大到小处理，段号均以运行前的编号为准。"""
import sys, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

tmp = os.path.join(tempfile.gettempdir(), "work_merge.docx")
pack("manuscript", tmp)
d = docx.Document(tmp)
P = d.paragraphs
ok = True
for n in sorted(map(int, sys.argv[1:]), reverse=True):
    p1, p2 = P[n], P[n + 1]
    if p1.style.name != p2.style.name:
        print("REFUSE", n, "样式不同", p1.style.name, p2.style.name)
        ok = False
        continue
    if p2._p.find(".//" + qn("w:sectPr")) is not None:
        print("REFUSE", n, "后一段含分节符")
        ok = False
        continue
    if any(br.get(qn("w:type")) == "page" for br in p2._p.iter(qn("w:br"))):
        print("REFUSE", n, "后一段含分页符")
        ok = False
        continue
    for child in list(p2._p):
        if child.tag == qn("w:pPr"):
            continue
        p1._p.append(child)
    p2._p.getparent().remove(p2._p)
    print("merged", n, n + 1)
if ok:
    d.save(tmp)
    unpack(tmp, "manuscript")
else:
    print("有拒绝项，未写回")
