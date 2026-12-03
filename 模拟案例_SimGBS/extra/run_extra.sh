#!/bin/bash
# 补充模拟（2026-12-03）：SimGBS 0.1.8 重新生成数据（追加 0.1×、0.25×）→ 复现性核对 → θ 敏感性 → 低深度分析
# 大文件放在 ~/simgbs-extra（不进仓库）；脚本、日志与 results_extra.json 进仓库。
set -u
W="$HOME/simgbs-extra"; R="$HOME/book-lowdepth-gs"; E="$R/模拟案例_SimGBS/extra"
LOG="$E/run_extra.log"
exec >>"$LOG" 2>&1
echo "== start $(date)"
cd "$W" || exit 1

# 1. 参考基因组：Ensembl release 112，Ovis_aries_rambouillet ARS-UI_Ramb_v2.0，24/25/26 号染色体
B=https://ftp.ensembl.org/pub/release-112/fasta/ovis_aries_rambouillet/dna
if [ ! -s sheep_chr24_26.fa.gz ]; then
  for c in 24 25 26; do
    f="Ovis_aries_rambouillet.ARS-UI_Ramb_v2.0.dna.primary_assembly.$c.fa.gz"
    ( for try in 1 2 3 4 5 6 7 8; do curl -sfSL -C - -o "$f" "$B/$f" && gunzip -t "$f" && break; sleep 30; done ) &
  done
  wait
  for c in 24 25 26; do gunzip -t "Ovis_aries_rambouillet.ARS-UI_Ramb_v2.0.dna.primary_assembly.$c.fa.gz" || { echo "download failed: chr$c"; exit 1; }; done
  (for c in 24 25 26; do gunzip -c "Ovis_aries_rambouillet.ARS-UI_Ramb_v2.0.dna.primary_assembly.$c.fa.gz"; done) | gzip > sheep_chr24_26.fa.gz
  echo "genome ready: $(gunzip -c sheep_chr24_26.fa.gz | grep '^>' | cut -c1-40 | tr '\n' ' ')"
fi

# 2. SimGBS 0.1.8（独立 Julia 项目 ~/simgbs-extra），输出到 out/
if [ ! -f out/depth_0.25_rep2.u16 ]; then
  julia --project="$W" "$E/run_simgbs_extra.jl" out sheep_chr24_26.fa.gz || { echo "SimGBS failed"; exit 1; }
fi

# 3. 下游分析：复现性核对 + θ 敏感性 + 0.1×/0.25×（θ 与原书一致取 25）
cd "$E" || exit 1
THETA=25 DEPTHS=0.1,0.25 "$R/.venv/bin/python" analysis_extra.py "$W/out" results_extra.json || { echo "analysis failed"; }
echo "== end $(date)"

# 4. 只提交 extra/ 下的文件（不碰书稿与 agent 的未提交改动）
cd "$R" && git add 模拟案例_SimGBS/extra && git commit -q -m "补充模拟：SimGBS 0.1.8 复现核对、θ 敏感性、0.1×/0.25× 深度结果" -- 模拟案例_SimGBS/extra && git push -q origin claude/revision
