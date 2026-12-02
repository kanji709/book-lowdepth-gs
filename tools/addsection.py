"""在书稿某段之后插入一组段落，格式逐段复制自现有段落（不重建文档）。
用法：python3 tools/addsection.py 源文件.txt 插入位置段号（或 b段号＝插在该段之前，用于表格之后） 标题模板段号 小标题模板段号 正文模板段号 [代码模板段号]
源文件每行一段：
  "# 文字"   → 标题（复制标题模板，段前分页）
  "## 文字"  → 小标题（复制小标题模板）
  "``` 文字" → 代码/公式行（复制代码模板；未给代码模板时用正文模板）
  "** 文字"  → 加粗的正文段（如“学习目标”标签）
  其余非空行 → 正文
格式复制函数沿用 tools/addappendix.py 的 mk()（去掉模板中的修订标记）。"""
import copy, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from addappendix import mk  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402


def main(a):
    # 插入位置写成 b段号（如 b1307）时，插在该段之前（紧跟其前一个元素，可以是表格）
    before = a[1].startswith('b')
    src, at, ti, ci, bi = a[0], int(a[1].lstrip('b')), int(a[2]), int(a[3]), int(a[4])
    di = int(a[5]) if len(a) > 5 else bi
    fd, path = tempfile.mkstemp(suffix='.docx'); os.close(fd)
    try:
        pack('manuscript', path)
        doc = docx.Document(path)
        P = doc.paragraphs
        tpl = {k: copy.deepcopy(P[i]._p) for k, i in dict(title=ti, chap=ci, body=bi, code=di).items()}
        anchor = P[at]._p.getprevious() if before else P[at]._p
        n = 0
        for line in open(src, encoding='utf8').read().splitlines():
            if not line.strip():
                continue
            if line.startswith('# '):
                kind, text = 'title', line[2:]
            elif line.startswith('## '):
                kind, text = 'chap', line[3:]
            elif line.startswith('``` '):
                kind, text = 'code', line[4:]
            elif line.startswith('** '):
                kind, text = 'bold', line[3:]
            else:
                kind, text = 'body', line
            el = mk(tpl['body' if kind == 'bold' else kind], text, page_break=(kind == 'title'))
            if kind == 'bold':  # 正文格式 + 加粗（如“学习目标”标签）
                for r in el.iter(qn('w:r')):
                    rpr = r.find(qn('w:rPr'))
                    if rpr is None:
                        rpr = OxmlElement('w:rPr'); r.insert(0, rpr)
                    # 架构顺序：rStyle, rFonts, b, bCs, ...
                    pos = sum(1 for c in rpr if c.tag in (qn('w:rStyle'), qn('w:rFonts')))
                    for t in ('w:bCs', 'w:b'):
                        if rpr.find(qn(t)) is None:
                            rpr.insert(pos, OxmlElement(t))
            anchor.addnext(el); anchor = el; n += 1
        doc.save(path)
        unpack(path, 'manuscript')
        print('已插入段落数', n)
    finally:
        os.remove(path)


if __name__ == '__main__':
    main(sys.argv[1:])
