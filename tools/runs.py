"""列出段落中含关键词的 run（含修订插入内的 run，不含已删除文字）。
用法：python3 tools/runs.py 段号 关键词[,关键词...] [段号 关键词 ...]
用于判断 rep.py 的旧文本是否落在单个 run 内。"""
import sys, os, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.text.run import Run  # noqa: E402

tmp = os.path.join(tempfile.gettempdir(), "work_runs.docx")
pack("manuscript", tmp)
d = docx.Document(tmp)
a = sys.argv[1:]
for i in range(0, len(a), 2):
    n, ks = int(a[i]), a[i + 1].split(",")
    p = d.paragraphs[n]
    rs = [Run(e, p).text for e in p._p.iter(qn("w:r"))
          if not any(x.tag == qn("w:del") for x in e.iterancestors())]
    for j, r in enumerate(rs):
        if any(k in r for k in ks):
            print(n, j, repr(r))
