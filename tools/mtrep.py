"""公式（OMML）内文字替换：python3 tools/mtrep.py 段号 公式序号 旧文字 新文字 [段号 序号 旧 新 ...]
公式序号为该段子元素序号（m:oMath 在 w:p 中的位置）；在该公式内把所有“完全等于旧文字”的 m:t
改为新文字（只改文字，不动公式结构）。旧文字也可以是某个 m:t 的子串（以 ~ 开头表示子串替换）。
任一项未命中则全部不写回。"""
import sys, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

tmp = os.path.join(tempfile.gettempdir(), "work_mtrep.docx")
pack("manuscript", tmp)
d = docx.Document(tmp)
P = d.paragraphs
a = sys.argv[1:]
ok = True
for i in range(0, len(a), 4):
    n, k, old, new = int(a[i]), int(a[i + 1]), a[i + 2], a[i + 3]
    kids = list(P[n]._p)
    c = kids[k] if k < len(kids) else None
    if c is None or c.tag != qn("m:oMath"):
        print("NOT MATH", n, k)
        ok = False
        continue
    hit = 0
    for m in c.iter(qn("m:t")):
        t = m.text or ""
        if old.startswith("~"):
            if old[1:] in t:
                m.text = t.replace(old[1:], new)
                hit += 1
        elif t == old:
            m.text = new
            hit += 1
    print(("ok" if hit else "MISS"), n, k, old, "->", new, hit)
    ok = ok and hit > 0
if ok:
    d.save(tmp)
    unpack(tmp, "manuscript")
else:
    print("未写回")
