"""把附录中的“X.Y 节”式节号引用改为全书统一的“第X章第Y节”（第10条）。
python3 tools/secref.py [起始段号]   只改 w:t 内完整出现的引用；跨 run 的打印出来手工处理。
同一函数 conv() 也用于 exercises/习题与答案.md。"""
import re, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CN = '〇一二三四五六七八九'
PAT = re.compile(r'(?:(?<=[一-鿿（，、：；])\s)?(?<![表图式\d.\-])(?<![表图] )([1-6])\.([1-6])(?:\s*[–-]\s*(?:([1-6])\.)?([1-6]))?\s*节')


def rep(m):
    c, a = int(m.group(1)), int(m.group(2))
    if m.group(4):
        c2 = int(m.group(3) or c)
        b = int(m.group(4))
        assert c2 == c, m.group(0)
        mid = '、' if b == a + 1 else '至'
        return f'第{CN[c]}章第{CN[a]}{mid}{CN[b]}节'
    return f'第{CN[c]}章第{CN[a]}节'


def conv(s):
    return PAT.subn(rep, s)


if __name__ == '__main__':
    from docx_dir import pack, unpack
    import docx
    from docx.oxml.ns import qn
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    tmp = os.path.join(tempfile.gettempdir(), 'work_secref.docx')
    pack('manuscript', tmp)
    d = docx.Document(tmp)
    tot = 0
    for i, p in enumerate(d.paragraphs):
        if i < start:
            continue
        for t in p._p.iter(qn('w:t')):
            if t.text:
                new, k = conv(t.text)
                if k:
                    t.text = new
                    tot += k
    d.save(tmp)
    unpack(tmp, 'manuscript')
    print('replaced', tot)
