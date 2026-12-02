"""图/表号顺延：python3 tools/renum.py 图 3 1 [增量，默认 1]
把全书（正文、表格、修订插入内）“图 3.N”（N ≥ 1）改为“图 3.(N+增量)”。
在 run 内做正则替换（不含已删除文字），保留公式/域/图片；
若某段落拼接文字中的匹配数多于 run 内替换数（编号被拆在多个 run 中），打印 SPLIT 供人工处理。
第一个参数为“附图”或“附表”时处理“附图 2-N”式编号；否则不处理附图、附表。"""
import os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack, unpack  # noqa: E402
import docx  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

kind, ch, start = sys.argv[1], sys.argv[2], int(sys.argv[3])
delta = int(sys.argv[4]) if len(sys.argv) > 4 else 1
pat = (re.compile(rf'({kind}\s*{ch}[-－])(\d+)') if kind.startswith('附')   # 附图 2-N、附表 3-N
       else re.compile(rf'(?<!附)({kind}\s*{ch}[.．])(\d+)'))


def sub(m):
    n = int(m.group(2))
    return m.group(1) + (str(n + delta) if n >= start else m.group(2))


def hits(t):
    return sum(1 for m in pat.finditer(t) if int(m.group(2)) >= start)


fd, path = tempfile.mkstemp(suffix='.docx'); os.close(fd)
pack('manuscript', path)
d = docx.Document(path)
total = 0
for i, p in enumerate(d.element.body.iter(qn('w:p'))):
    runs = [r for r in p.iter(qn('w:r')) if not any(a.tag == qn('w:del') for a in r.iterancestors())]
    ts = [t for r in runs for t in r.iter(qn('w:t'))]
    joined = ''.join(t.text or '' for t in ts)
    want = hits(joined)
    if not want:
        continue
    done = 0
    for t in ts:
        if t.text and hits(t.text):
            done += hits(t.text)
            t.text = pat.sub(sub, t.text)
    total += done
    if done != want:
        print('SPLIT', i, joined[:60])
d.save(path)
unpack(path, 'manuscript')
os.remove(path)
print('replaced', total)
