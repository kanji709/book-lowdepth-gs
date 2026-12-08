"""今晚任务 K3：由 docs/作者审阅清单.csv 生成 docs/作者审阅清单说明.md。
运行：python3 docs/k3_summary.py（先运行 docs/k1_checklist.py）。
"""
import csv, os, re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "作者审阅清单.csv"), encoding="utf-8-sig")))
TYPES = ["⚠需作者决定", "待作者决定", "公式勘误", "待作者核实", "待作者补充", "草稿待审定"]
ORDER = ["第一章", "第二章", "第三章", "第四章", "第五章", "第六章", "附录一", "附录二", "附录三", "附录四", "附录五",
         "后记"]
# 粗略工时假设（分钟）
MIN = {"A": 1, "B": 5, "C": 15, "公式勘误": 20, "⚠": 15, "per1000": 10}


def chap(r):
    c = r["chapter"].split(" ")[0]
    return c if c in ORDER else "跨章/全书"


T, Cc, W, ids = defaultdict(Counter), defaultdict(Counter), defaultdict(int), defaultdict(list)
for r in rows:
    c = chap(r)
    T[c][r["type"]] += 1
    if r["category"]:
        Cc[c][r["category"]] += 1
    if r["type"] == "草稿待审定":
        W[c] += int(re.search(r"约 (\d+) 字", r["context"]).group(1))
    ids[(c, r["type"])].append(r["id"])

def fid(pat):
    hit = [r["id"] for r in rows if re.search(pat, r["text"])]
    return "、".join(hit) if hit else "?"


chs = [c for c in ORDER if c in T] + ["跨章/全书"]


def minutes(c):
    m = sum(Cc[c][k] * MIN[k] for k in "ABC")
    m += T[c]["公式勘误"] * MIN["公式勘误"] + (T[c]["⚠需作者决定"] + T[c]["待作者决定"]) * MIN["⚠"]
    m += W[c] / 1000 * MIN["per1000"]
    return m


tot = Counter(r["type"] for r in rows)
cat = Counter(r["category"] for r in rows if r["category"])
L = []
L.append("# 作者审阅清单说明（今晚任务 K3）\n")
L.append("清单文件：`docs/作者审阅清单.csv`（UTF-8 带 BOM，Excel 可直接打开；由 `docs/k1_checklist.py` 生成，"
         "分类规则见 `docs/k2_categories.py`，本说明由 `docs/k3_summary.py` 生成）。"
         "段号为 `tools/paras.py` 段号（以最近一次运行 k1_checklist.py 时的书稿为准），书稿改动后会变化，定位时请用 text/context 列检索。"
         "最后一列 author_decision 留空，供作者填写。\n")
L.append("## 一、按类型计数\n")
L.append("| 类型 | 条数 | 说明 |\n|---|---|---|")
desc = {"⚠需作者决定": "修改日志中仍未关闭的决定项（人工归并去重，注明日志行号）",
        "待作者决定": "正文中的【待作者决定：……】",
        "公式勘误": "正文段末的 M-n 标注，对应 docs/公式勘误建议.md",
        "待作者核实": "正文中的【待作者核实……】（不含 M-n）",
        "待作者补充": "正文中的【待作者补充/填写……】",
        "草稿待审定": "【草稿，待作者审定】开头的段落范围（附录二、四、五各算一个整体范围）"}
for t in TYPES:
    L.append(f"| {t} | {tot[t]} | {desc[t]} |")
L.append(f"| 合计 | {len(rows)} | |\n")
L.append("## 二、待作者核实/补充/决定的分类（K2）\n")
L.append(f"共 {sum(cat.values())} 条：\n")
L.append(f"- **A {cat['A']} 条**：大概可以直接接受（删去标注即可）。多数是“原文数字无出处，已删，正文现为定性表述”；"
         "少数写明了书中已有依据（如第二章段 691 → 第五章图 5.3、附录二.2；第五章段 1364 → 图 3.7、图 5.6）。"
         "建议批量快速过一遍。")
L.append(f"- **B {cat['B']} 条**：只需确认或填写一个数字、名称、报价或做一个决定（如 KGD 英文全称、GitHub/Zenodo、"
         "第五章补充一的 7 项单价、后记四项、补充模拟注记的改写）。")
L.append(f"- **C {cat['C']} 条**：需要补文献（Bellot 2018、Abdollahi-Arpanahi 2020、Legarra & Reverter 2018、"
         "Gerard 2018、APY、Sved 1971、数量遗传学教材、MACE、纳米孔 adaptive sampling、法律条文等）。"
         "宜与第12条参考文献的整体决定一起处理。\n")
L.append("## 三、按章计数\n")
L.append("| 章 | ⚠决定 | 待决定 | 公式 M-n | 待核实 | 待补充 | 草稿范围（字数） | A/B/C | 粗估工时 |")
L.append("|---|---|---|---|---|---|---|---|---|")
for c in chs:
    t = T[c]
    abc = "/".join(str(Cc[c][k]) for k in "ABC")
    m = minutes(c)
    L.append(f"| {c} | {t['⚠需作者决定']} | {t['待作者决定']} | {t['公式勘误']} | {t['待作者核实']} | {t['待作者补充']} | "
             f"{t['草稿待审定']}（约 {W[c]:,} 字） | {abc} | 约 {m / 60:.1f} h |")
L.append("")
L.append(f"粗估工时的假设：A 类每条 {MIN['A']} 分钟、B 类 {MIN['B']} 分钟、C 类 {MIN['C']} 分钟（查找并录入文献）、"
         f"每条公式勘误 {MIN['公式勘误']} 分钟（在 Word 中改 OMML）、每个决定项 {MIN['⚠']} 分钟、草稿每千字 "
         f"{MIN['per1000']} 分钟（通读并改写）。“跨章/全书”一行只按每项 {MIN['⚠']} 分钟计，其中几项明显更费时，"
         "见下文。这些只是数量级参考。\n")
L.append("## 四、建议的处理顺序\n")
L.append("**第一步：先做决定项（会影响后面所有修改）**\n")
L.append(f"1. 是否在 Word 中先接受全部修订（{fid("修订插入是否先全部接受")}）。建议先接受，再做任何手工修改，否则修订痕迹与新改动混在一起。")
L.append(f"2. 结构性决定：第9条节内小结（{fid("^第9条")}，看 docs/小结合并草案.md，约 2 h）、D2–D9 补充的位置与编号（{fid("D2–D9")}）、"
         f"第六章前三节是否用精简稿（{fid("第六章精简草案四项")}，docs/第六章精简草案.md，约 1 h）。这些决定会删除或移动大段文字，"
         "先定下来可避免审定了随后被删的草稿。")
L.append(f"3. 符号统一（{fid("^符号统一")}，docs/符号表草稿.md）：决定后再改 OMML，避免公式改两遍。")
L.append(f"4. 补充模拟相关（{fid("^θ：|是否补做 0.1×|预实验是在被评估个体|是否补充 0.1×|补充模拟写入正文|补充模拟显示|补充模拟中硬判")}）：补充模拟已完成并与原模拟逐位一致，读 `docs/补充模拟报告.md` 后决定是否采纳第五章表 5.7/图 5.8、第三章图 3.9 与附录一“五”，"
         "并改写带“补充模拟显示”注记的原句（段 1317、1333、1302）。")
L.append(f"5. 第12条参考文献（{fid("^第12条")}，docs/参考文献审计.md，61 条未引用，约 3–4 h）：与 C 类补文献合并处理。\n")
L.append("**第二步：按章处理**（每章内建议顺序：公式勘误 → C 类补文献 → B 类确认 → A 类批量删标注 → 通读草稿）\n")
L.append(f"- 第五章工作量最大（待核实 {T['第五章']['待作者核实']} 条，草稿约 {W['第五章']:,} 字，其中第三节八个“补充”占多数），可分两次。")
L.append("- 第四章公式勘误最多（7 条 M-n，含 M-1 概率 GRM 对角元方向、M-6 扰动公式、M-8 收缩目标，属实质性错误）。")
L.append(f"- 第二章待核实 {T['第二章']['待作者核实']} 条中 {Cc['第二章']['A']} 条为 A 类，可很快清掉；"
         f"其余多为背景数字与机制的文献核对（C 类 {Cc['第二章']['C']} 条）。")
L.append("- 附录二（约 1 万字，标准理论）、附录四/五（习题与答案，约 1.6 万字）以通读为主；附录三三张表主要检查列宽与"
         "“首次出现”列。")
L.append("- 后记四项由作者填写。\n")
L.append(f"**第三步：Word 中目视检查**（{fid("^Word 中目视检查")}，约 2 h）：新图表尺寸与列宽、附录版式、更新目录域、“延伸阅读”分页、图 1.8/1.9 图题。\n")
L.append("## 五、各章条目编号速查\n")
for c in chs:
    def fmt(lst):
        nums = [int(x[1:]) for x in lst]
        if len(lst) > 1 and nums == list(range(nums[0], nums[0] + len(nums))):
            return f"{lst[0]}–{lst[-1]}"
        return "、".join(lst)
    parts = [f"{t} {fmt(ids[(c, t)])}" for t in TYPES if ids[(c, t)]]
    L.append(f"- {c}：" + "；".join(parts))
L.append("\n（编号连续时只给首尾；筛选请用 CSV 的 chapter 列。）")
open(os.path.join(HERE, "作者审阅清单说明.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
