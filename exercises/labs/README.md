# 上机题脚本（exercises/labs/）

【草稿，待作者审定】配合书末附录四（各章习题）与附录五（参考答案）中的上机题。只需要 Python 3 与 numpy；数据为仓库中的 `模拟案例_SimGBS/results.json`。在仓库根目录或本目录下运行均可，例如：

    python3 exercises/labs/lab_ch3.py

| 脚本 | 对应习题 | 内容 |
|---|---|---|
| `lab_ch1_ch2.py` | 1.7、2.8、2.9 | 泊松覆盖比例；检出率与泊松期望；杂合位点漏检概率（公式与蒙特卡罗） |
| `lab_ch3.py` | 3.8、3.9 | 各深度剂量 r²（期望剂量与 HMM 填充）；参考面板规模的影响 |
| `lab_ch4.py` | 4.5、4.8、4.9 | 小样本 VanRaden GRM；期望剂量 GRM 按 c、c² 压缩（第四章表 4.5）；表 4.3 示例数据的三种 GRM（调用 `figures/worked_examples.py`） |
| `lab_ch5_ch6.py` | 5.8、5.9、6.7 | 准确度与预测能力换算（第五章表 5.4）；固定预算（表 5.6）；各深度准确度比；第五章表 5.1 GBLUP 小算例 |
| `lab_appendix2.py` | A2.1、A2.2 | 表格法 A 矩阵；动物模型 MME、GEBV 与可靠性（附录二.3、二.4 算例） |
| `_common.py` | — | 读取 results.json 的公用函数 |

各脚本输出的数字与附录五答案一致；全部答案数值的核对脚本是 `exercises/check_answers.py`。
