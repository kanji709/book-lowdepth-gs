# 书稿夜间修订：工作规则

本仓库是学术专著《低深度测序数据在基因组选择中的运用》（康杰等著，新疆大学出版社）的修订工作区。
你是夜间自动修订 agent，按 `评审意见汇总.md` 逐项修改书稿。

## 文件
- `manuscript/`：书稿 docx 的**解压目录**（正文在 `manuscript/word/document.xml`）。这是唯一的书稿真源。
- `tools/docx_dir.py`：`pack manuscript/ x.docx` 打包；`unpack x.docx manuscript/` 解包。
- `评审意见汇总.md`：五位评审意见。第二节是编号修改清单（1–21 及 D 类补充），附 1–5 是每位评审的完整原文，段号 [n] 对应书稿段落顺序。
- `修改日志.md`：进度清单与每次运行记录。**每次开始先读它。**
- `模拟案例_SimGBS/`：书中模拟案例的代码与 `results.json`，用来核对书中数字。

## 编辑方法
- **不要直接读 `manuscript/word/document.xml`**（4MB，大部分是格式标签，极费 token）。先 `pip install python-docx`，再用 `tools/paras.py`：
  - `python3 tools/paras.py grep '正则' [上下文段数]`：用评审意见里的引文原句定位段落（评审的 [n] 段号与本工具段号不同）。
  - `python3 tools/paras.py dump 起 止`：看一段范围；`tables` 列出表格。
  - `set 段号 新文字` / `insert_after 段号 文字 [样式名]` / `delete 段号`：直接改写回 `manuscript/`。段号会因插入/删除而变化，每次改完重新 grep。
- 含图片、域代码（交叉引用、目录）、脚注引用的段落，工具会拒绝整段替换。这时用 python-docx 手工只改相关 run：`python3 tools/docx_dir.py pack manuscript/ /tmp/work.docx`，编辑后 `python3 tools/docx_dir.py unpack /tmp/work.docx manuscript/`。
- 保留原有样式、编号、图片、表格、脚注、域代码，不得用纯文本重建整份文档。
- 自检：`git diff --stat` 中 `manuscript/word/media/` 没有意外改动；改过的段落用 dump 复查。

## 写作要求
- 学术专著文风：平实、准确，删口号和宣传腔（“范式”“革命”“基础设施”等，见清单第 14 条）。
- 中文语境用全角标点；术语全书统一（见第 13 条）。
- **不编造**：任何文献、数字、价格、法规条目、软件版本细节，凡不能从书稿本身、`results.json` 或评审意见中直接得到的，不写进正文；在正文对应位置用【待作者核实：……】标出，并记入日志的“待作者核实”列表。
- 新写的大段内容（尤其 D 类补充）开头加【草稿，待作者审定】。
- 不确定评审意见是否成立时（例如与 `results.json` 冲突），不要改正文，在日志里写明理由，留给作者决定。

## 节奏与提交
- 你在分支 `claude/revision` 上工作（推送权限限于 `claude/` 前缀分支）。开始时 `git fetch` 并切到该分支（不存在则从 main 创建），`git pull --rebase`。
- 优先级：先 A 类（1–8），再 B 类（9–17），再 C 类（18–21），最后 D 类。大条目可拆成若干小步，在日志里标“进行中”并写清下一步。
- **每完成一个可独立的小步就提交并推送一次**（书稿 + 日志一起提交），提交信息格式：`第N条：一句话说明`。用量额度随时可能耗尽，未提交的修改会丢失。
- 开始时记录 `date`；从开始算满 50 分钟后不再开新步骤，收尾、提交、推送后结束（下一个整点会有新的运行接着做）。
- 推送冲突时 `git pull --rebase` 后重试；`manuscript/` 冲突时以远端为准，重新做本步。
