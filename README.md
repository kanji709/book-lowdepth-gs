# 书稿修订仓库

- 书稿以解压形式存放在 `manuscript/`，夜间 agent 在分支 `claude/revision` 上修改，进度见 `修改日志.md`。
- 拿到最新 docx：
  ```
  git pull
  git checkout claude/revision && git pull
  python3 tools/docx_dir.py pack manuscript/ 修订稿_$(date +%Y%m%d).docx
  ```
- 你自己在 Word 里改过之后，同步回仓库：
  ```
  python3 tools/docx_dir.py unpack 你的文件.docx manuscript/
  git add -A && git commit -m "作者修改" && git push
  ```
  （先确认 agent 不在运行，即悉尼时间 8:00–23:59 之间。）
