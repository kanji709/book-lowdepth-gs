"""删除孤立的行内公式对象（周围文字已被修订删除、公式本身残留）。
用法：python3 tools/rmmath.py 段号 子元素序号 公式文字 [段号 序号 文字 ...]
子元素序号与公式文字须与当前书稿一致（先用孤立公式扫描核对），任一不符则全部不写回。
多个对象按段号、序号从大到小删除，序号均以运行前为准。"""
import sys, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

tmp = os.path.join(tempfile.gettempdir(), "work_rmmath.docx")
pack("manuscript", tmp)
d = docx.Document(tmp)
P = d.paragraphs
a = sys.argv[1:]
items = sorted(((int(a[i]), int(a[i + 1]), a[i + 2]) for i in range(0, len(a), 3)), reverse=True)


def txt(e):
    return "".join(x.text or "" for x in e.iter() if x.tag in (qn("w:t"), qn("m:t")))


ok = True
targets = []
for n, k, t in items:
    kids = list(P[n]._p)
    c = kids[k] if k < len(kids) else None
    if c is None or c.tag != qn("m:oMath") or txt(c) != t:
        print("MISMATCH", n, k, t, None if c is None else (c.tag, txt(c)))
        ok = False
    else:
        targets.append((n, k, c))
if ok:
    for n, k, c in targets:
        c.getparent().remove(c)
        print("removed", n, k)
    d.save(tmp)
    unpack(tmp, "manuscript")
else:
    print("未写回")
