"""抽取各章节内“小结”与章末“本章小结”原文，写入 docs/小结合并草案.md（第一步：原文汇编）。
python3 docs/s2_summaries.py"""
import re, sys
sys.path.insert(0, 'tools')
from paras import load, ptext

doc, _ = load()
T = [ptext(p).replace('⟦', '').replace('⟧', '').strip() for p in doc.paragraphs]
first_app = next(i for i, t in enumerate(T) if t.startswith('附录一'))
starts = [i for i, t in enumerate(T) if re.match(r'^第[一二三四五六]章 ', t) and i < first_app]
HEAD = re.compile(r'^(第[一二三四五六七]节|[一二三四五六七八九十]+、|\d+[．.]\s*\S{0,12}$|参考文献$|延伸阅读$|补充[一二三四五六七八]：)')
SUM = re.compile(r'^(第[一二三四五六七]节\s*)?(本章小结|小结|[一二三四五六七八九十]+、\s*小结.*|\d+[．.]\s*小结.*|第[一二三四五六七]节\s*小结)$')
out = ['# 小结合并草案（今晚任务 S2，第 9 条）', '',
       '【草稿，待作者审定】第一步：由 docs/s2_summaries.py 汇编各章的节内小结与章末小结原文（段号为 tools/paras.py 段号，2026-12-03 夜）。'
       '第二步（待下一次运行）：在每章末给出合并后的“本章小结”草稿，保留每个不同的要点。书稿未改动。', '']
for c in range(6):
    s = starts[c]
    e = starts[c + 1] if c < 5 else first_app
    out.append(f'## 第{"一二三四五六"[c]}章')
    i = s
    while i < e:
        t = T[i]
        if SUM.match(t.replace('\n', '')):
            sec = next((T[k] for k in range(i, s - 1, -1) if re.match(r'^第[一二三四五六七]节', T[k])), '章首')
            out.append(f'### 段 {i}「{t}」（所在：{sec[:20]}）')
            j = i + 1
            while j < e and not HEAD.match(T[j]) and not T[j].startswith('图 ') and not T[j].startswith('表 '):
                if T[j]:
                    out.append(f'- [{j}] {T[j]}')
                j += 1
            out.append('')
            i = j
        else:
            i += 1
    out.append('#### 合并草稿：【待下一次运行撰写】')
    out.append('')
open('docs/小结合并草案.md', 'w', encoding='utf8').write('\n'.join(out) + '\n')
print('\n'.join(l for l in out if l.startswith('#')))
