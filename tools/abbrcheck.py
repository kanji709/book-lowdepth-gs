"""各章正文中缩略语“首次使用早于本章定义”或“本章未定义”的检查（只报告，不修改）。
python3 tools/abbrcheck.py
缩略语表取自 docs/t2_terms.py 的 ABBR；各章正文范围按章标题与“关键术语”段自动确定（跳过学习目标）。"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'docs'))
import t2_terms as T2  # noqa: E402
from paras import load, ptext  # noqa: E402


def chapters(T):
    app1 = next(i for i, t in enumerate(T) if t.startswith('附录一'))
    heads = [i for i, t in enumerate(T[:app1]) if re.match(r'^第[一二三四五六]章 ', t.strip())]
    out = []
    for k, h in enumerate(heads):
        end = heads[k + 1] if k + 1 < len(heads) else app1
        kt = next((i for i in range(h, end) if T[i].startswith('关键术语：')), h)
        out.append((T[h].strip()[:3], kt + 1, end))
    return out


def is_def(t, s, e):
    """缩写位于全角括号内且括号内另有英文全称或中文名，视为定义。"""
    left = t.rfind('（', 0, s)
    if left < 0 or t.rfind('）', 0, s) > left:
        return False
    inner = t[left + 1:s]
    if len(inner.strip(' ,，')) > 0:
        return True  # （English, ABBR） 或 （中文，ABBR）
    # 中文（ABBR）：括号紧跟缩写且括号前为汉字
    return left > 0 and '一' <= t[left - 1] <= '鿿' and t[e:e + 1] in ('）', '，', ',')


def main():
    doc, _ = load()
    T = [ptext(p).replace('⟦', '').replace('⟧', '') for p in doc.paragraphs]
    abbrs = [a[0] for a in T2.ABBR[1:]]
    for name, a, b in chapters(T):
        for ab in abbrs:
            pat = re.compile(r'(?<![A-Za-z])' + re.escape(ab) + r'(?![A-Za-z])')
            first = None
            dfn = None
            for i in range(a, b):
                t = T[i]
                for m in pat.finditer(t):
                    d = is_def(t, m.start(), m.end())
                    if first is None:
                        first = (i, d, t[max(0, m.start() - 30):m.end() + 5])
                    if d and dfn is None:
                        dfn = i
            if first and not first[1]:
                print(name, ab, '首次', first[0], '定义', dfn, '|', first[2].replace('\n', ' '))


if __name__ == '__main__':
    main()
