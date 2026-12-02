"""在某段之后插入“表题 + 表格”（表题在表上方，格式复制自书稿已有表题与表格）。

用法: python3 tools/addtable.py 段号 "表 2.2 表题" 数据.json
数据.json: 二维数组（第一行为表头）。新表插在该段之后。
模板：表题段=第一个以“表 X.Y ”开头的短段落；表格=紧随其后的表（表头与正文行格式沿用其第 1、2 行）。
"""
import copy, json, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.text.paragraph import Paragraph  # noqa: E402
from docx.table import Table  # noqa: E402

CAP = re.compile(r"^表\s*\d+[.．]\d+\s")


def set_cell_text(tc, text):
    ps = tc.findall(qn("w:p"))
    for extra in ps[1:]:
        tc.remove(extra)
    p = ps[0]
    runs = p.findall(qn("w:r"))
    if not runs:
        r = docx.oxml.OxmlElement("w:r"); p.append(r); runs = [r]
    for r in runs[1:]:
        p.remove(r)
    r = runs[0]
    for child in list(r):
        if child.tag != qn("w:rPr"):
            r.remove(child)
    t = docx.oxml.OxmlElement("w:t"); t.text = text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)


def build(tpl_tbl, data):
    tbl = copy.deepcopy(tpl_tbl)
    rows = tbl.findall(qn("w:tr"))
    head, body = rows[0], rows[1] if len(rows) > 1 else rows[0]
    for r in rows:
        tbl.remove(r)
    ncol = len(data[0])
    grid = tbl.find(qn("w:tblGrid"))
    gcs = grid.findall(qn("w:gridCol"))
    total = sum(int(g.get(qn("w:w"))) for g in gcs)
    for g in gcs:
        grid.remove(g)
    for _ in range(ncol):
        g = docx.oxml.OxmlElement("w:gridCol"); g.set(qn("w:w"), str(total // ncol)); grid.append(g)
    for i, rowdata in enumerate(data):
        tr = copy.deepcopy(head if i == 0 else body)
        tcs = tr.findall(qn("w:tc"))
        for tc in tcs:
            tr.remove(tc)
        base = tcs[1] if (i > 0 and len(tcs) > 1) else tcs[0]
        first = tcs[0]
        for j in range(ncol):
            tc = copy.deepcopy(first if j == 0 else base)
            tcPr = tc.find(qn("w:tcPr"))
            if tcPr is not None and tcPr.find(qn("w:tcW")) is not None:
                tcPr.find(qn("w:tcW")).set(qn("w:w"), str(total // ncol))
                tcPr.find(qn("w:tcW")).set(qn("w:type"), "dxa")
            set_cell_text(tc, str(rowdata[j]))
            tr.append(tc)
        tbl.append(tr)
    return tbl


def main(a):
    idx, cap, data = int(a[0]), a[1], json.load(open(a[2], encoding="utf8"))
    if not (CAP.match(cap) or cap.startswith("附表")):
        sys.exit("表题须以“表 X.Y ”或“附表”开头")
    fd, path = tempfile.mkstemp(suffix=".docx"); os.close(fd)
    try:
        pack("manuscript", path)
        doc = docx.Document(path)
        ps = doc.paragraphs
        cap_t = next(p for p in ps if CAP.match(p.text.strip()) and len(p.text) < 60
                     and p._p.getnext() is not None and p._p.getnext().tag == qn("w:tbl"))
        tpl = cap_t._p.getnext()
        newcap = copy.deepcopy(cap_t._p)
        anchor = ps[idx]
        anchor._p.addnext(newcap)
        capp = Paragraph(newcap, anchor._parent)
        runs = capp.runs
        runs[0].text = cap
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
        tbl = build(tpl, data)
        newcap.addnext(tbl)
        doc.save(path)
        unpack(path, "manuscript")
        print(f"已在段 {idx} 后插入表题与表格：{cap}")
    finally:
        os.remove(path)


if __name__ == "__main__":
    main(sys.argv[1:])
