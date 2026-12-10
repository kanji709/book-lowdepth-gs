"""今晚任务 K1/K2：生成 docs/作者审阅清单.csv（UTF-8 BOM）。

运行（仓库根目录）：python3 docs/k1_checklist.py [--dump]
--dump 只打印 待作者核实 条目（供 K2 人工分类），不写文件。
K2 的分类在 docs/k2_categories.py 中按 id 手工给出（键为 K-编号对应的
段号 + 文字前缀，避免段号变化时错配）。
"""
import csv, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from paras import load  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

MT = "{http://schemas.openxmlformats.org/officeDocument/2006/math}t"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "作者审阅清单.csv")

CHAPTERS = [  # (起始段号, 名称)，以 2026-12-04 00:00 段号为准，脚本会按标题文字重新定位
    ("^第一章.导论与研究背景$", "第一章"), ("^第二章 低深度测序数据的特征与获取$", "第二章"),
    ("^第三章 低深度测序的数据解析与基因型重建$", "第三章"),
    ("^第四章 基于低深度测序的基因组关系矩阵$", "第四章"),
    ("^第五章 ?低深度测序在基因组选择中的建模与", "第五章"), ("^第六章 ?应用前景与发展趋势$", "第六章"),
    ("^附录一　模拟案例的复现说明$", "附录一"), ("^附录二　数量遗传学与统计基础$", "附录二"),
    ("^附录三　符号", "附录三"), ("^附录四　各章习题$", "附录四"), ("^附录五　习题参考答案$", "附录五"),
    ("^后  记$", "后记"),
]
SEC_RE = re.compile(r"^(第[一二三四五六]节.{0,30}|二\.[1-8]　.{0,45})$")
HEAD_RE = re.compile(r"^(第[一二三四五六七八九十]+[章节]|[一二三四五六七八九十]+、|补充[一二三四五六七八九]|"
                     r"二\.[1-8]　|附录[一二三四五]|参考文献|延伸阅读|本章小结|学习目标|后\s*记|（[一二三四五六七八九]）)")


def ptext(el):
    out = []
    for t in el.iter(qn("w:t"), qn("w:tab"), MT):
        if any(a.tag == qn("w:del") for a in t.iterancestors()):
            continue
        out.append("\t" if t.tag == qn("w:tab") else (t.text or ""))
    return "".join(out)


def collect():
    """返回 [(段号标签, 段号整数, 文字, 是否表内)]，按文档顺序；表内段落标为“表内(段 N 后)”。"""
    doc, path = load()
    os.remove(path)
    body = doc.element.body
    rows, idx = [], -1
    for ch in body.iterchildren():
        if ch.tag == qn("w:p"):
            idx += 1
            rows.append((str(idx), idx, ptext(ch), False))
        else:
            for p in ch.iter(qn("w:p")):
                rows.append((f"表内（段{idx}后）", idx, ptext(p), True))
    return rows


def locate(rows):
    """给每行加上 章、节。目录（段 310–320）与正文标题同名，取正文中第二次以后的匹配：用“最后一个
    满足段号递增”的规则——依次找每个章名在上一章之后的第一个“短段”匹配，且跳过目录区。"""
    starts, pos = [], 0
    toc_end = 0
    for i, (_, n, t, tab) in enumerate(rows):  # 目录区：第一章标题出现两次，第二次（段 310 起）是目录
        pass
    for pat, name in CHAPTERS:
        r = re.compile(pat)
        hits = [i for i, (_, n, t, tab) in enumerate(rows) if not tab and i >= pos and r.search(t.strip()) and len(t) < 40]
        if not hits:
            continue
        # 第一章：取第一个；其余各章：跳过目录区（段 310–320 一带：其后紧接另一章名）
        i = hits[0]
        for h in hits:
            nxt = rows[h + 2][2] if h + 2 < len(rows) else ""
            if not re.match(r"^第[一二三四五六]章", nxt.strip()):
                i = h
                break
        starts.append((i, name))
        pos = i + 1
    out, ci, chap, sec = [], 0, "前言", ""
    for i, row in enumerate(rows):
        while ci < len(starts) and i >= starts[ci][0]:
            chap, sec = starts[ci][1], ""
            ci += 1
        t = row[2].strip()
        if not row[3] and SEC_RE.match(t):
            sec = t.split("　")[0].split(" ")[0] if not t.startswith("二.") else t.split("　")[0]
        out.append(row + (chap, sec))
    return out


MARK = re.compile(r"【(待作者核实|待作者补充|待作者填写|待作者决定|待补)[^】]*】")
DRAFT = "【草稿，待作者审定】"


def nonspace_len(s):
    return len(re.sub(r"\s", "", s))


def items(rows):
    res = []
    n = len(rows)
    for i, (lab, num, t, tab, chap, sec) in enumerate(rows):
        for m in MARK.finditer(t):
            note = m.group(0)
            # 两种写法：“公式勘误建议 M-n”与“见 docs/公式勘误建议.md M-n”（如段 922 的 M-19）
            mm = re.search(r"公式勘误建议(?:\.md)? (M-\d+(?:[、，,]\s*M-\d+)*)", note)
            pre = t[:m.start()]
            pre = MARK.sub("", pre).replace(DRAFT, "")
            ctx = pre[-40:] if pre.strip() else MARK.sub("", t[m.end():])[:40]
            typ = "公式勘误" if mm else {"待作者核实": "待作者核实", "待作者决定": "待作者决定"}.get(m.group(1), "待作者补充")
            res.append(dict(type=typ, chapter=f"{chap}{(' ' + sec) if sec else ''}", paragraph=lab,
                            text=note, context=ctx.strip(), mref=mm.group(1) if mm else ""))
        if DRAFT in t:
            # 范围：到下一个标题段 / 下一个草稿标记 / 章末之前
            j = i + 1
            after0 = t.split(DRAFT, 1)[1].strip()
            prev0 = rows[i - 1][2].strip() if i > 0 else ""
            whole = bool(re.match(r"^附录[一二三四五]", after0) or re.match(r"^附录[一二三四五]", prev0))
            while j < n:
                lj, nj, tj, tabj, cj, sj = rows[j]
                s = tj.strip()
                if cj != chap or DRAFT in tj:
                    break
                if whole:
                    j += 1
                    continue
                if rows[j - 1][2].strip().startswith("关键术语"):
                    break
                if not tabj and len(s) <= 40 and HEAD_RE.match(s):
                    break
                j += 1
            seg = rows[i:j]
            prev = rows[i - 1][2].strip() if i > 0 else ""
            after = t.split(DRAFT, 1)[1].strip()
            if after and len(after) <= 40 and HEAD_RE.match(after):
                title = after
            elif not t.split(DRAFT)[0].strip() == "" and len(t.split(DRAFT)[0].strip()) <= 40:
                title = t.split(DRAFT)[0].strip()
            elif len(prev) <= 40 and HEAD_RE.match(prev):
                title = prev
            else:
                title = re.sub(r"【[^】]*】", "", after)[:30] + "……"
            last = str(seg[-1][1])
            rng = lab if last == lab else f"{lab}–{last}"
            length = sum(nonspace_len(MARK.sub("", r[2]).replace(DRAFT, "")) for r in seg)
            res.append(dict(type="草稿待审定", chapter=f"{chap}{(' ' + sec) if sec else ''}", paragraph=rng,
                            text=title, context=f"约 {length} 字（不计空白与【】标注），正文 {sum(1 for r in seg if not r[3])} 段"
                            + ("，含表格" if any(r[3] for r in seg) else ""), mref=""))
    return res


def log_warnings():
    sys.path.insert(0, HERE)
    from k2_categories import warn_rows
    lines = open(os.path.join(HERE, "..", "修改日志.md"), encoding="utf-8").read().splitlines()
    return warn_rows(lines)


if __name__ == "__main__":
    rows = locate(collect())
    it = items(rows)
    if "--dump" in sys.argv:
        for x in it:
            if x["type"] in ("待作者核实", "待作者补充", "待作者决定"):
                print(f"{x['paragraph']}\t{x['chapter']}\t{x['text']}\t…{x['context']}")
        sys.exit()
    if "--drafts" in sys.argv:
        for x in it:
            if x["type"] == "草稿待审定":
                print(f"{x['paragraph']}\t{x['chapter']}\t{x['text']}\t{x['context']}")
        sys.exit()
    sys.path.insert(0, HERE)
    try:
        from k2_categories import categorize, warn_action
    except ImportError:
        categorize = lambda x: ("", "")  # noqa: E731
        warn_action = lambda x: ""  # noqa: E731
    mnotes = {}
    for line in open(os.path.join(HERE, "公式勘误建议.md"), encoding="utf-8"):
        m = re.match(r"\| (M-\d+) \| [^|]*\| [^|]*\| ([^|]*)\|", line)
        if m:
            mnotes[m.group(1)] = m.group(2).strip()
    allit = it + log_warnings()
    order = {"⚠需作者决定": 0, "待作者决定": 0, "公式勘误": 1, "待作者核实": 2, "待作者补充": 3, "草稿待审定": 4}
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "type", "chapter", "paragraph", "text", "context", "category", "suggested_action",
                    "author_decision"])
        k = 0
        for x in sorted(allit, key=lambda x: order[x["type"]]):  # 稳定排序：同类按文档顺序
            k += 1
            cat, act = "", ""
            if x["type"] in ("待作者核实", "待作者补充", "待作者决定"):
                cat, act = categorize(x)
            elif x["type"] == "公式勘误":
                act = "；".join(f"{m}：{mnotes.get(m, '')}" for m in re.findall(r"M-\d+", x["mref"]))
                act = "按 docs/公式勘误建议.md 改 OMML（" + act + "）"
            elif x["type"] == "草稿待审定":
                act = "通读审定：保留/改写/删除，审定后删去【草稿，待作者审定】"
            else:
                act = x.get("action", "")
            w.writerow([f"K{k:03d}", x["type"], x["chapter"], x["paragraph"], x["text"], x["context"], cat, act, ""])
    from collections import Counter
    print(Counter(x["type"] for x in allit))
    print("written", OUT)
