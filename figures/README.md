# Figures

| Manuscript caption | Source script / function | Media file in manuscript/word/media |
|---|---|---|
| 图 3.3 填充精度（原 3.1） | 模拟案例_SimGBS/figs.py → fig_imp_depth | claude_fig1.png |
| 图 3.6 MAF 分层（原 3.2） | figs.py → fig_imp_maf | claude_fig2.png |
| 图 3.7 参考面板规模（原 3.3） | figs.py → fig_imp_ref | claude_fig3.png |
| 图 4.4 GRM 对角元/非对角元（12-02 时为 4.1） | figs.py → fig_grm | claude_fig4.png |
| 图 5.2 GBLUP 准确度（原 5.1） | figs.py → fig_gs_depth | claude_fig5.png |
| 图 5.6 固定预算（12-01 时为 5.2） | figs.py → fig_budget | claude_fig6.png |
| 图 1.1–1.9 | 模拟案例_SimGBS/fig_ch12.py → f1_1 … f1_9 | claude_fig7 … claude_fig15.png |
| 图 2.1–2.12 | fig_ch12.py → f2_1 … f2_12 | claude_fig16 … claude_fig27.png |
| (publisher logo) | — | image1.tiff |

New figures added from 2026-12-01: script `figures/make_extra_figs.py`, PNGs in `figures/out/`
(agent appends rows below).
| 图 5.3 名义遗传力随深度（12-02 时为 5.2） | figures/make_extra_figs.py → fig_h2_depth | 新增（out/fig_h2_depth.png） |
| 图 3.4 检出率 vs 泊松（12-02 时为 3.2） | make_extra_figs.py → fig_callrate_poisson | 新增 |
| 图 3.8 LD 衰减（12-02 时为 3.5） | make_extra_figs.py → fig_ld_decay | 新增 |
| 图 2.16 后验概率 vs 读段（原 2.14） | make_extra_figs.py → fig_posterior_reads | 新增（本章 GL/GP 一节在第二章，不是第三章） |
| 图 2.14 杂合漏检概率（原 2.13） | make_extra_figs.py → fig_het_undercall | 新增（插在图 2.12 之后） |
| 图 2.13 泊松读段数分布（F1，12-03） | make_extra_figs.py → fig_read_poisson | media/image15.png（新增） |
| 图 2.15 杂合子读段二项分布（F2，12-03） | make_extra_figs.py → fig_het_binom | media/image16.png（新增） |
| 图 3.1 参考单倍型 HMM 镶嵌示意（F3，12-03） | make_extra_figs.py → fig_hmm_mosaic | media/image17.png（新增） |
| 图 3.2 分型与填充流程（F4，12-03） | make_extra_figs.py → fig_imp_workflow | media/image18.png（新增） |
| 图 3.5 杂合子期望剂量分布（F6，12-03） | make_extra_figs.py → fig_dosage_het | media/image19.png（新增） |
| 图 4.3 示例三种 GRM 热图（F7，12-03） | make_extra_figs.py → fig_toy_grm | media/image20.png（新增） |
| 图 4.1 VanRaden GRM 计算步骤示意（F8，12-03） | make_extra_figs.py → fig_vanraden_flow | media/image21.png（新增） |
| 图 4.2 特征值谱与正定性修正（F9，12-03，示例模拟） | make_extra_figs.py → fig_eig_bending | media/image22.png（新增） |
| 图 4.6 GRM 尺度与名义遗传力（F10，12-03） | make_extra_figs.py → fig_grm_h2 | media/image23.png（新增） |
| 图 5.1 GBLUP 流程示意（F11，12-03） | make_extra_figs.py → fig_gblup_flow | media/image24.png（新增） |
| 图 5.4 GEBV 回归系数（离散度）随深度（F13，12-03） | make_extra_figs.py → fig_gs_slope | media/image25.png（新增） |
| 图 5.5 每年选择响应 vs r、L（F15，12-03） | make_extra_figs.py → fig_gain_vs_r | media/image26.png（新增） |
| 图 5.9 验证方案示意（F12，12-03；12-04 补充模拟插入图 5.8 后顺延） | make_extra_figs.py → fig_validation_designs | media/image27.png（新增） |
| 图 6.1 成本构成与可负担样本数（F16，12-03） | make_extra_figs.py → fig_cost_structure | media/image28.png（新增） |
| 图 6.2 分阶段实施路线（F18，12-03） | make_extra_figs.py → fig_roadmap | media/image29.png（新增） |
| 图 4.5 GRM 收缩 vs c（12-02 时为 4.2） | make_extra_figs.py → fig_grm_shrink | 新增 |
| 图 5.7 解析近似 r vs N（12-02 时为 5.4） | make_extra_figs.py → fig_accuracy_vs_n | 新增（Me=1000 为示意假设） |
| 图 6.3 分型策略流程（12-02 时为 6.1） | make_extra_figs.py → fig_decision_flow | 新增（据第五章“补充二”，草稿） |

Updates on 2026-12-03 (night task "textbook"):
- 图 5.2 (`fig_h2_depth`, media/image2.png): y-axis label changed to plain text 名义遗传力估计值（REML）; same pixel size (1440×960).
- No figure renumbering tonight. Table numbers shifted: 第三章 new 表 3.1 (old 3.1→3.2, 3.2→3.3); 第五章 new 表 5.1 and 5.3 (old 5.1→5.2, 5.2→5.4, 5.3→5.5); new 表 4.4 and 5.6.

Worked examples (`figures/worked_examples.py`, numbers printed by `python3 figures/worked_examples.py <name>`):

| Book location | Function | What it computes |
|---|---|---|
| 第四章 表 4.2–4.3 | d2 | 3×4 toy GRM, three ways |
| 第五章 表 5.5 (选择响应) | d3 | R = i·r·σ_A/L |
| 附录二.1 | b1 | single-locus mean, α, breeding values, σ²_A, σ²_D |
| 附录二.3 / 习题 A2.1 | b3 (`amat`) | tabular A matrix, inbreeding |
| 附录二.4–二.5 / 习题 A2.2 | b4 | animal-model MME, û, reliabilities |
| 第五章 表 5.1 (W1) | w1 | GBLUP with a 4×4 example G, GEBV of unphenotyped animal |
| 第三章 表 3.1 (W3) | w3 | D, r², D′ from a 2×2 haplotype table |
| 第四章 表 4.5 (W4), 第五章 表 5.4 (W2) | (inline, results.json) | see 修改日志.md for the one-liners |

| Appendix figures (附图, no chapter renumbering) | Source | Media |
|---|---|---|
| 附图 2-5 HWE 基因型频率（附录二.7） | make_extra_figs.py → fig_hwe | media/image10.png（新增） |
| 附图 2-3 MME 算例表型离差与 BLUP（附录二.4） | make_extra_figs.py → fig_mme_toy | media 新增 |
| 附图 2-4 截断选择（附录二.6） | make_extra_figs.py → fig_truncation | media 新增 |
| 附图 2-1 单基因座回归（附录二.1） | make_extra_figs.py → fig_single_locus | media 新增 |
| 附图 2-6 LD 理论衰减（附录二.7） | make_extra_figs.py → fig_ld_theory | media 新增 |
| 附图 2-2 示例系谱与 A 矩阵（附录二.3，F20） | make_extra_figs.py → fig_pedigree_A | media/image30.png（新增） |

- 2026-12-03 08:10 起：第三章新增图 3.1（F3），原图 3.1–3.5 顺延为 3.2–3.6（用 tools/renum.py 全书替换，22 处）。上表“原”字标注为旧号。
- 随后第三章再新增图 3.2（F4），原 3.2–3.6 再顺延为 3.3–3.7（renum.py，22 处）。
- 随后第三章再新增图 3.5（F6），原 3.5–3.7 顺延为 3.6–3.8（renum.py，13 处）。F5 跳过（与图 3.3 重复）。
- 第四章新增图 4.1（F7），原 4.1–4.2 顺延为 4.2–4.3（renum.py，11 处）。
- 第四章再新增图 4.1（F8），F7 的热图改为 4.2，原 4.1–4.2 再顺延为 4.3–4.4（renum.py，14 处）。
- 第四章再新增图 4.2（F9），其后 4.2–4.4 顺延为 4.3–4.5（renum.py，14 处）。
- 第五章新增图 5.1（F11），原 5.1–5.4 顺延为 5.2–5.5（renum.py，24 处）。
- 第五章新增图 5.4（F13），原 5.4–5.5 顺延为 5.5–5.6（renum.py，15 处）。
- 第五章新增图 5.5（F15），原 5.5–5.6 顺延为 5.6–5.7（renum.py，15 处）。F14 跳过（与图 5.7 同一公式、同一坐标）。tools/addsection.py 新增“b段号”用法，可插在表格之后。
- 第六章新增图 6.1（F16），原 6.1 顺延为 6.2（renum.py，3 处）。
- 第六章新增图 6.2（F18），原 6.2 顺延为 6.3（renum.py，3 处）。F17 跳过（见修改日志）。

## 2026-12-04 补充模拟（今晚任务 X3/X4）
- `make_extra_figs.py` 新增 `fig_extra_budget`、`fig_extra_gs`、`fig_extra_theta`，数据为 results.json + `模拟案例_SimGBS/extra/results_extra.json`。
- 插入书稿：图 5.8 = fig_extra_budget（media/image31.png），图 3.9 = fig_extra_theta（media/image32.png）；fig_extra_gs 只在报告中使用（正文只写一句）。原图 5.8（验证方案）顺延为图 5.9。
- `data_table_5_6_extra.json`：表 5.6 的数据（addtable.py 输入）；`x4_ch3.txt`、`x4_app1.txt`：第三章、附录一插入段落的源文本（addsection.py 输入）。

- 2026-12-10：上面两张表中的图表号已按现稿更正（验证方案示意为图 5.9；算例表号 d2 → 表 4.2–4.3、d3 → 表 5.5、W4 → 表 4.5、W2 → 表 5.4）；fig_roadmap（图 6.2）与 fig_hwe（附图 2-5）图内交叉引用已改为现编号并重绘。
