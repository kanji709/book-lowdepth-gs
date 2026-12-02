"""在书稿某段之后插入一组段落，格式逐段复制自现有段落（不重建文档）。
用法：python3 tools/addsection.py 源文件.txt 插入位置段号 标题模板段号 小标题模板段号 正文模板段号 [代码模板段号]
源文件每行一段：
  "# 文字"   → 标题（复制标题模板，段前分页）
  "## 文字"  → 小标题（复制小标题模板）
  "``` 文字" → 代码/公式行（复制代码模板；未给代码模板时用正文模板）
  其余非空行 → 正文
格式复制函数沿用 tools/addappendix.py 的 mk()（去掉模板中的修订标记）。"""
import copy, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from addappendix import mk  # noqa: E402


def main(a):
    src, at, ti, ci, bi = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4])
    di = int(a[5]) if len(a) > 5 else bi
    fd, path = tempfile.mkstemp(suffix='.docx'); os.close(fd)
    try:
        pack('manuscript', path)
        doc = docx.Document(path)
        P = doc.paragraphs
        tpl = {k: copy.deepcopy(P[i]._p) for k, i in dict(title=ti, chap=ci, body=bi, code=di).items()}
        anchor = P[at]._p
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
            else:
                kind, text = 'body', line
            el = mk(tpl[kind], text, page_break=(kind == 'title'))
            anchor.addnext(el); anchor = el; n += 1
        doc.save(path)
        unpack(path, 'manuscript')
        print('已插入段落数', n)
    finally:
        os.remove(path)


if __name__ == '__main__':
    main(sys.argv[1:])
