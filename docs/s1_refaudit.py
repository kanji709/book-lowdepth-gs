"""生成 docs/参考文献审计.md：python3 docs/s1_refaudit.py
逐章：参考文献表中未被正文引用的条目（并按标题关键词在本章正文中找可能的引用位置）、
正文引用但表中缺失的条目、格式不一致之处。只读书稿，不改参考文献表。"""
import os, re, sys
sys.path.insert(0, 'tools')
from paras import load, ptext

doc, _ = load()
T = [ptext(p).replace('⟦', '').replace('⟧', '') for p in doc.paragraphs]
first_app = next(i for i, t in enumerate(T) if t.startswith('附录一'))
starts = [i for i, t in enumerate(T) if re.match(r'^第[一二三四五六]章 ', t.strip()) and i < first_app]
heads = [i for i, t in enumerate(T) if t.strip() == '参考文献']
CIT = re.compile(r'([A-Z][A-Za-zÀ-ÿ\-]+(?:\s[A-Z][A-Za-zÀ-ÿ\-]+)?)(?: et al\.| and [A-Z][A-Za-zÀ-ÿ\-]+(?: [a-z]+ [A-Za-z]+)?| 与 [A-Z][A-Za-zÀ-ÿ\-]+)?[,，]\s*((?:19|20)\d\d)')
out = ['# 参考文献审计（今晚任务 S1）', '',
       '【草稿，待作者审定】由 docs/s1_refaudit.py 生成；只读书稿，未改动任何参考文献条目（第12条待作者决定）。'
       '“未引用”按“第一作者姓 + 年份”在本章正文中字面检索判断；“可能的引用位置”按标题中的软件名/关键词检索，仅供参考。段号为 tools/paras.py 段号（2026-12-03 夜）。', '']
NAMES = ['第一章', '第二章', '第三章', '第四章', '第五章', '第六章']
for c in range(6):
    s = starts[c]
    h = [x for x in heads if x > s][0]
    end = starts[c + 1] if c < 5 else first_app
    body = list(T[s:h])
    # 不把今晚新增的章首“学习目标/关键术语”与章末“延伸阅读”当作正文
    skip = False
    for k, t in enumerate(body):
        if t.strip() in ('学习目标', '延伸阅读'):
            skip = True
        if skip:
            body[k] = ''
        if t.startswith('关键术语：'):
            skip = False
    refs = [(i, T[i].strip()) for i in range(h + 1, end) if T[i].strip() and not T[i].startswith('后')]
    refs = [(i, r) for i, r in refs if re.search(r'(19|20)\d\d', r)]
    out.append(f'## {NAMES[c]}（参考文献 {len(refs)} 条，段 {h + 1}–{end - 1}）')
    unc, keyset = [], set()
    for i, r in refs:
        sur = re.match(r'([A-Za-zÀ-ÿ\'\-]+)', r).group(1)
        yr = re.search(r'(19|20)\d\d', r).group(0)
        keyset.add((sur, yr))
        hit = any(re.search(re.escape(sur) + r'[^（）()]{0,40}?' + yr, t) for t in body)
        if not hit:
            title = re.split(r'\.\s', r, maxsplit=1)[1] if '. ' in r else r
            kws = [w for w in re.findall(r'[A-Za-z][A-Za-z0-9\-]{2,}', title.split('[')[0])
                   if (any(ch.isupper() for ch in w[1:]) or any(ch.isdigit() for ch in w)) and len(w) >= 3]
            where = ''
            for kw in kws:
                for k, t in enumerate(body):
                    if kw in t:
                        m = t.index(kw)
                        where = f'段 {s + k}：“…{t[max(0, m - 25):m + 25]}…”（关键词 {kw}）'
                        break
                if where:
                    break
            unc.append((i, r[:110], where or '本章正文未找到对应论述，建议作者判断是否删除或在相关处补引'))
    out.append('')
    out.append(f'### 未被本章正文引用的条目（{len(unc)} 条）')
    out.append('| 段 | 条目 | 可能的引用位置 / 建议 |')
    out.append('|---|---|---|')
    for i, r, w in unc:
        out.append(f'| {i} | {r} | {w} |')
    miss = {}
    for k, t in enumerate(body):
        for m in CIT.finditer(t):
            sur = m.group(1).split()[0]
            yr = m.group(2)
            if (sur, yr) not in keyset and not any(s0.lower() == sur.lower() and y0 == yr for s0, y0 in keyset):
                miss.setdefault((sur, yr), s + k)
    out.append('')
    out.append(f'### 正文引用但本章参考文献表中未找到（{len(miss)} 处，按“姓 + 年”判断）')
    for (sur, yr), k in sorted(miss.items(), key=lambda x: x[1]):
        out.append(f'- {sur}, {yr}（首次见段 {k}）')
    fmt = []
    for i, r in refs:
        probs = []
        if not re.search(r'\[(J|M|C|D|R|EB/OL|Z|S|N|P)\]', r):
            probs.append('缺文献类型标识（如 [J]）')
        if re.search(r'\bet al\b(?!\.)', r):
            probs.append('et al 后缺句点')
        if '，' in r or '：' in r:
            probs.append('英文条目中有全角标点')
        if not r.rstrip().endswith('.'):
            probs.append('末尾无句点')
        if probs:
            fmt.append(f'- 段 {i}：{"；".join(probs)}（{r[:50]}…）')
    out.append('')
    out.append(f'### 格式不一致（{len(fmt)} 条，GB/T 7714 常见项的机械检查）')
    out += fmt or ['- 未发现']
    out.append('')
open(os.path.join('docs', '参考文献审计.md'), 'w', encoding='utf8').write('\n'.join(out) + '\n')
print('\n'.join(l for l in out if l.startswith('#')))
