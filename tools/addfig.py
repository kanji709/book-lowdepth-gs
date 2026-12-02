"""在书稿某段之后插入一幅新图和图题，格式沿用书稿已有的图段与图题段。

用法（仓库根目录）:
  python3 tools/addfig.py 段号 图片.png "图 3.5 图题文字" [宽度cm，默认14]
段号用 tools/paras.py grep 查得；新图插在该段之后，图题紧随其后。
图片请先放到 figures/ 下并提交（脚本与 PNG 都要进仓库）。

替换已有的图（例如改图例）不要用本工具：直接用同名、同宽高比的 PNG 覆盖
manuscript/word/media/ 中对应文件（对应关系见 figures/README.md）。
"""
import copy, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm  # noqa: E402
from docx.text.paragraph import Paragraph  # noqa: E402

MS = "manuscript"
CAP = re.compile(r"^图\s*\d+[.．]\d+\s")


def has_drawing(p):
    return any(True for _ in p._p.iter(qn("w:drawing")))


def blank_after(anchor_p, template_p):
    """在 anchor 之后插入一个空段，段落属性(pPr)复制自 template。"""
    new = copy.deepcopy(template_p._p)
    for child in list(new):
        if child.tag != qn("w:pPr"):
            new.remove(child)
    anchor_p._p.addnext(new)
    return Paragraph(new, anchor_p._parent)


def main(a):
    if len(a) < 3:
        sys.exit(__doc__)
    idx, img, cap = int(a[0]), a[1], a[2]
    width = float(a[3]) if len(a) > 3 else 14.0
    if not os.path.exists(img):
        sys.exit(f"找不到图片 {img}")
    if not (CAP.match(cap) or cap.startswith("附图")):
        sys.exit("图题须以“图 X.Y ”或“附图”开头，例如“图 3.5 不同深度下杂合子漏检概率”")
    fd, path = tempfile.mkstemp(suffix=".docx")
    os.close(fd)
    try:
        pack(MS, path)
        doc = docx.Document(path)
        ps = doc.paragraphs
        fig_t = next(p for p in ps if has_drawing(p))
        cap_t = next(p for p in ps if CAP.match(p.text.strip()) and len(p.text) < 60)
        anchor = ps[idx]
        pic_p = blank_after(anchor, fig_t)
        pic_p.add_run().add_picture(img, width=Cm(width))
        cap_p = blank_after(pic_p, cap_t)
        r = cap_p.add_run(cap)
        # 图题 run 格式沿用模板图题第一个 run
        if cap_t.runs and cap_t.runs[0]._r.rPr is not None:
            r._r.insert(0, copy.deepcopy(cap_t.runs[0]._r.rPr))
        doc.save(path)
        unpack(path, MS)
        print(f"已在段 {idx} 后插入图（段 {idx + 1}）和图题（段 {idx + 2}）：{cap}")
    finally:
        if os.path.exists(path):
            os.remove(path)


if __name__ == "__main__":
    main(sys.argv[1:])
