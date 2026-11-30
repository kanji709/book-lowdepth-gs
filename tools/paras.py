"""按段号查看和修改书稿正文，避免直接读 document.xml（省 token）。

段号 = python-docx 的 doc.paragraphs 下标（只含正文段落，不含表格内文字），
与《评审意见汇总》里的 [n] 段号不一定相同，定位时请用引文原句 grep。

用法（在仓库根目录运行，需 pip install python-docx）:
  python3 tools/paras.py dump 起 止            # 打印 [段号] (样式) 文字
  python3 tools/paras.py grep 正则 [上下文行数]  # 搜索段落
  python3 tools/paras.py tables                 # 列出所有表格的大小和首行
  python3 tools/paras.py set 段号 新文字          # 替换整段文字（保留第一个 run 的格式）
  python3 tools/paras.py insert_after 段号 文字 [样式名]
  python3 tools/paras.py delete 段号
修改类命令会直接写回 manuscript/。含图片、域代码（交叉引用/目录）或脚注引用的段落
会被拒绝修改，这类段落请用 python-docx 手工只改相关 run。
"""
import copy, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

MS = "manuscript"
UNSAFE = [qn("w:drawing"), qn("w:pict"), qn("w:object"), qn("w:fldChar"),
          qn("w:instrText"), qn("w:fldSimple"), qn("w:footnoteReference"),
          qn("w:endnoteReference")]


def load():
    fd, path = tempfile.mkstemp(suffix=".docx")
    os.close(fd)
    pack(MS, path)
    return docx.Document(path), path


def save(doc, path):
    doc.save(path)
    unpack(path, MS)
    os.remove(path)


def ptext(p):
    """含修订插入(w:ins)的文字，不含修订删除(w:del)；插入内容用 ⟦ ⟧ 标出。"""
    out = []
    for el in p._p.iter(qn("w:t"), qn("w:tab"), qn("w:br")):
        if el.tag != qn("w:t"):
            out.append("\t" if el.tag == qn("w:tab") else "\n")
            continue
        anc = [a.tag for a in el.iterancestors()]
        if qn("w:del") in anc:
            continue
        out.append(("⟦%s⟧" % el.text) if qn("w:ins") in anc and el.text else (el.text or ""))
    return "".join(out)


def show(i, p):
    style = p.style.name if p.style is not None else ""
    print(f"[{i}] ({style}) {ptext(p)}")


def check_safe(p, i):
    if any(True for _ in p._p.iter(qn("w:ins"), qn("w:del"))):
        sys.exit(f"段 {i} 含修订标记(w:ins/w:del)，set/delete 会破坏修订；请用 tools/rep.py 做 run 级替换。")
    bad = [t.split("}")[1] for t in UNSAFE if any(True for _ in p._p.iter(t))]
    if bad:
        sys.exit(f"段 {i} 含 {','.join(bad)}，拒绝整段替换；请手工只改相关 run。")


def main(a):
    if len(a) < 1:
        sys.exit(__doc__)
    cmd = a[0]
    doc, path = load()
    ps = doc.paragraphs
    try:
        if cmd == "dump":
            s = int(a[1]) if len(a) > 1 else 0
            e = int(a[2]) if len(a) > 2 else len(ps) - 1
            for i in range(max(0, s), min(e, len(ps) - 1) + 1):
                show(i, ps[i])
            print(f"-- 共 {len(ps)} 段")
        elif cmd == "grep":
            rx = re.compile(a[1])
            ctx = int(a[2]) if len(a) > 2 else 0
            for i, p in enumerate(ps):
                if rx.search(ptext(p)):
                    for j in range(max(0, i - ctx), min(len(ps), i + ctx + 1)):
                        show(j, ps[j])
                    if ctx:
                        print("--")
        elif cmd == "tables":
            for k, t in enumerate(doc.tables):
                first = " | ".join(c.text.strip()[:15] for c in t.rows[0].cells) if t.rows else ""
                print(f"表{k}: {len(t.rows)}行×{len(t.columns)}列  首行: {first}")
        elif cmd == "set":
            i, text = int(a[1]), a[2]
            p = ps[i]
            check_safe(p, i)
            runs = p.runs
            if runs:
                runs[0].text = text
                for r in runs[1:]:
                    r._r.getparent().remove(r._r)
            else:
                p.add_run(text)
            save(doc, path); path = None
            print(f"已替换段 {i}")
        elif cmd == "insert_after":
            i, text = int(a[1]), a[2]
            p = ps[i]
            new = copy.deepcopy(p._p)
            for child in list(new):
                if child.tag != qn("w:pPr"):
                    new.remove(child)
            p._p.addnext(new)
            from docx.text.paragraph import Paragraph
            np_ = Paragraph(new, p._parent)
            if len(a) > 3:
                np_.style = doc.styles[a[3]]
            np_.add_run(text)
            save(doc, path); path = None
            print(f"已在段 {i} 后插入新段 {i + 1}")
        elif cmd == "delete":
            i = int(a[1])
            p = ps[i]
            check_safe(p, i)
            p._p.getparent().remove(p._p)
            save(doc, path); path = None
            print(f"已删除段 {i}（后续段号前移）")
        else:
            sys.exit(__doc__)
    finally:
        if path and os.path.exists(path):
            os.remove(path)


if __name__ == "__main__":
    main(sys.argv[1:])
