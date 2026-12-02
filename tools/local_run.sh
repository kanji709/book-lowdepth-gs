#!/bin/bash
# Nightly local revision run (launched hourly 0:00-7:00 by launchd).
R="$HOME/book-lowdepth-gs"
LOG="$HOME/Library/Logs/book-revision/$(date +%Y%m%d-%H%M).log"
LOCK="/tmp/book-revision.lock"
CLAUDE="$HOME/.local/bin/claude"
export PATH="$R/.venv/bin:$HOME/.local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
exec >>"$LOG" 2>&1
# long-lived token from `claude setup-token` (file contains: export CLAUDE_CODE_OAUTH_TOKEN=...)
[ -f "$HOME/.book-revision-token" ] && . "$HOME/.book-revision-token"
echo "== start $(date)"
[ -x "$CLAUDE" ] || { echo "claude CLI not installed at $CLAUDE"; exit 1; }
mkdir "$LOCK" 2>/dev/null || { echo "another run is active; skipping"; exit 0; }
trap 'rmdir "$LOCK"' EXIT
cd "$R" || exit 1
git fetch -q origin
if git rev-parse -q --verify claude/revision >/dev/null; then git checkout -q claude/revision
elif git ls-remote --exit-code --heads origin claude/revision >/dev/null; then git checkout -q -b claude/revision origin/claude/revision
else git checkout -q -b claude/revision main; fi
git pull -q --rebase origin claude/revision 2>/dev/null || true

PROMPT='You are the overnight revision agent for the academic monograph 《低深度测序数据在基因组选择中的运用》. This run is one of an hourly series (0:00-7:00 Sydney time); runs continue each other'"'"'s progress. You are on branch claude/revision (already checked out and pulled).
1. Run `date` and note the start time.
2. Read CLAUDE.md (rules, mandatory) and 修改日志.md (progress) in full, then only the parts of 评审意见汇总.md relevant to the current item.
3. FIRST: if 今晚任务.md exists and its Progress list still has unfinished tasks, work on those tasks in the listed order, following its rules (its rules override the hard rules below only where it says so explicitly, e.g. standard textbook theory). Only when all of them are done, go back to 修改日志.md. Otherwise: work through items by priority A(1-8) -> B(9-17) -> C(18-21) -> D(D1-D9), continuing from the first unfinished or in-progress item. Split big items into small steps. Use tools/paras.py as described in CLAUDE.md (python-docx, matplotlib, numpy and scipy are already installed; do not pip install).
4. After each small step: update 修改日志.md (status, next step, items for the author to verify/decide), then `git add -A && git commit -m "第N条：一句话说明" && git push -u origin claude/revision`. Usage limits may cut you off at any time, so never batch commits.
5. Once 50 minutes have passed since the start, start no new step: append a run record to 修改日志.md (date/time, what was done, next step), commit, push, and stop.
Hard rules: never invent references, numbers, prices, regulations or software details. Anything not directly supported by the manuscript, 模拟案例_SimGBS/results.json or the review comments gets marked in the text as 【待作者核实：……】 and listed in the log. Large new passages start with 【草稿，待作者审定】. If a review comment conflicts with results.json or you are unsure it is valid, do not change the text; log it as "⚠ 需作者决定". Keep all styles, images, tables and numbering; never rebuild the document from plain text. Write the manuscript in Chinese.'

# hard stop after 55 minutes
perl -e 'alarm shift; exec @ARGV' 3300 "$CLAUDE" -p "$PROMPT" \
  --model opus \
  --permission-mode acceptEdits \
  --allowedTools "Read" "Edit" "Write" "Glob" "Grep" \
    "Bash(date*)" "Bash(git *)" "Bash(python3 *)" "Bash(python *)" \
    "Bash(ls *)" "Bash(wc *)" "Bash(head *)" "Bash(tail *)" "Bash(cat *)" "Bash(grep *)" "Bash(sed -n *)" \
    "Bash(cp *)" "Bash(mkdir *)" "Bash(sips *)" "Bash(shasum *)" "Bash(file *)" \
  --disallowedTools "Bash(git push --force*)" "Bash(git push -f*)" "Bash(git reset --hard*)" "Bash(rm -rf*)"
echo "== claude exit $? at $(date)"
# safety net: commit/push anything left uncommitted
if [ -n "$(git status --porcelain)" ]; then
  git add -A && git commit -qm "自动保存：运行结束时未提交的修改" && git push -q -u origin claude/revision
fi
echo "== end $(date)"
