书中第三章第四节、第四章第五节、第五章第二节模拟案例的复现材料

1. run_simgbs.jl  —— 调用 SimGBS.jl 生成数据（需 Julia 1.10 + SimGBS 0.1.8）
   julia run_simgbs.jl <输出目录> sheep_chr24_26.fa.gz
   参考基因组：Ensembl release 112, Ovis_aries_rambouillet ARS-UI_Ramb_v2.0, 24/25/26 号染色体合并
2. analysis.py    —— 下游分析（Python 3.13: numpy, scipy, numba）
   THETA=25 python analysis.py <输出目录> results.json
3. figs.py        —— 作图（matplotlib，宋体）
   python figs.py results.json figs/
results.json 为书中所有数值的原始结果；figs/ 为插入书稿的图片（300 dpi）。
随机种子固定，结果可复现。

4. digest.py     —— 绵羊 24–26 号染色体 ApeKI 虚拟酶切统计（图 2.5、2.8、2.9 及第二章相关数值）
5. fig_ch12.py   —— 第一、二章 21 幅插图（python fig_ch12.py figs_ch1-2/ <SimGBS输出目录>，需先运行 digest.py）
