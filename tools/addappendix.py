"""把 exercises/习题与答案.md 写入书稿末尾（附录二、附录三）。格式复制自现有附录：
标题=“附录　模拟案例的复现说明”段，章小标题=“一、软件环境”段，正文=附录首个正文段，代码=“using SimGBS”段。
用法：python3 tools/addappendix.py 附录标题段号 小标题段号 正文段号 代码段号 末段段号
（段号用 tools/paras.py grep 查得；只能运行一次，重复运行会重复插入。）"""
import copy, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402

MD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'exercises', '习题与答案.md')
INTRO = {
    '二': '【草稿，待作者审定】各章习题按章编号；括号内的星号表示难度（★ 至 ★★★），并注明所考查的章节。上机题使用的 results.json 与复现代码见附录一。',
    '三': '【草稿，待作者审定】计算题给出主要步骤与结果，概念题给出要点并注明对应章节，上机题给出参考代码及其输出，讨论题给出参考要点；其他论证充分的答案同样可以接受。',
}


def parse(md):
    items, part, in_code = [], None, False
    for line in md.split('\n'):
        if line.startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            items.append(('code', line)); continue
        if line.startswith('# 附录'):
            part = line[len('# 附录'):][0]
            items.append(('title', '附录' + line[len('# 附录'):]))
            items.append(('body', INTRO[part]))
        elif line.startswith('## ') and part:
            items.append(('chap', line[3:]))
        elif part and line.strip():
            items.append(('body', line))
    return items


def mk(tpl, text, page_break=False):
    p = copy.deepcopy(tpl)
    ppr = p.find(qn('w:pPr'))
    for ch in list(p):
        if ch.tag != qn('w:pPr'):
            p.remove(ch)
    # 去掉模板里的“修订插入”标记，避免把整附录标成同一批修订
    if ppr is not None:
        rp = ppr.find(qn('w:rPr'))
        if rp is not None:
            for x in rp.findall(qn('w:ins')):
                rp.remove(x)
        pb = ppr.find(qn('w:pageBreakBefore'))
        if pb is not None:
            pb.set(qn('w:val'), '1' if page_break else '0')
    r0 = tpl.find('.//' + qn('w:r'))
    r = copy.deepcopy(r0)
    for ch in list(r):
        if ch.tag != qn('w:rPr'):
            r.remove(ch)
    rp = r.find(qn('w:rPr'))
    if rp is not None:
        for x in rp.findall(qn('w:ins')) + rp.findall(qn('w:del')):
            rp.remove(x)
    t = OxmlElement('w:t'); t.text = text
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    r.append(t); p.append(r)
    return p


def main(a):
    ti, ci, bi, di, last = map(int, a)
    fd, path = tempfile.mkstemp(suffix='.docx'); os.close(fd)
    try:
        pack('manuscript', path)
        doc = docx.Document(path)
        P = doc.paragraphs
        tpl = dict(title=P[ti]._p, chap=P[ci]._p, body=P[bi]._p, code=P[di]._p)
        tpl = {k: copy.deepcopy(v) for k, v in tpl.items()}
        anchor = P[last]._p
        n = 0
        for kind, text in parse(open(MD, encoding='utf8').read()):
            el = mk(tpl[kind], text, page_break=(kind == 'title'))
            anchor.addnext(el); anchor = el; n += 1
        doc.save(path)
        unpack(path, 'manuscript')
        print('已插入段落数', n)
    finally:
        os.remove(path)


if __name__ == '__main__':
    main(sys.argv[1:])
