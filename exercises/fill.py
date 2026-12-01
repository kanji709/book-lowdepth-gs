"""把某章的习题与答案写入 习题与答案.md 的占位处。python3 exercises/fill.py 章名(如 第四章) 习题文件 答案文件"""
import sys, os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '习题与答案.md')
s = open(p, encoding='utf8').read()
ch, qf, af = sys.argv[1:4]
q = open(qf, encoding='utf8').read().strip(); a = open(af, encoding='utf8').read().strip()
PH = '（待写）'
for body in (q, a):
    i = s.index('## ' + ch)
    # 找到第一个仍是占位符的该章
    while True:
        j = s.index(PH, i)
        nxt = s.find('\n## ', i + 3)
        if nxt == -1 or j < nxt:
            break
        i = s.index('## ' + ch, i + 3)
    s = s[:j] + body + s[j + len(PH):]
open(p, 'w', encoding='utf8').write(s)
print('ok', ch, '剩余占位符', s.count(PH))
