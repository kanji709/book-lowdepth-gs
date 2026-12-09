"""表格单元格替换（单元格只有一个 w:t 时整格替换文字，保留格式）。

用法：python3 tools/cellrep.py 表序 行 列 旧文本 新文本 [表序 行 列 旧 新 ...]
表序为 doc.tables 下标（paras.py tables 所列）；旧文本须与该格全文一致。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paras import load, save  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

a = sys.argv[1:]
doc, path = load()
ok = True
for i in range(0, len(a), 5):
    k, r, c, old, new = int(a[i]), int(a[i + 1]), int(a[i + 2]), a[i + 3], a[i + 4]
    ts = list(doc.tables[k].rows[r].cells[c]._tc.iter(qn("w:t")))
    if len(ts) != 1 or ts[0].text != old:
        print("MISS", k, r, c, [t.text for t in ts])
        ok = False
        continue
    ts[0].text = new
    print("ok", k, r, c)
if ok:
    save(doc, path)
else:
    os.remove(path)
    print("未写回（有 MISS）")
