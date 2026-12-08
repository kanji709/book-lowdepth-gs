"""附录三（符号、缩略语与中英文术语对照）的数据源与首次出现位置查找。
python3 docs/t2_terms.py 输出目录  → 写出 sym.json、abbr.json、terms.json（供 tools/addtable.py 使用）。
术语按拼音排序（拼音键为手工给出）；“首次出现”由脚本在正文（不含目录、章首学习目标/关键术语）中查找。"""
import json, os, re, sys
sys.path.insert(0, 'tools')
from paras import load, ptext

CN = '一二三四五六七'
SYM = [
    ('符号', '含义', '说明（书中旧记法）'),
    ('y', '表型观测向量', ''),
    ('X, Z', '固定效应、随机效应的设计（关联）矩阵', '第一、四章亦以 Z 表示标准化基因型矩阵'),
    ('b', '固定效应向量', '第二、五章部分公式记为 β'),
    ('u, û', '育种值（加性遗传效应）向量及其 BLUP', '第二章记为 g'),
    ('e', '残差向量', '第一章部分公式记为 ϵ'),
    ('P, G, E', '表型值、基因型值、环境离差（附录二.1）', 'G 在第二、三章亦指基因型，在第四、五章指 GRM'),
    ('A, D, I', '加性效应（育种值）、显性离差、上位离差', 'A 亦指加性关系矩阵'),
    ('A', '系谱加性关系矩阵（a_ij = 2f_ij）', ''),
    ('G, Ĝ, G₀', '基因组关系矩阵、其估计、真实 GRM', '第四章亦有 G_true'),
    ('x_ij', '个体 i 在位点 j 的基因型剂量（0、1、2 或期望剂量）', '第三章亦记为 G_ij'),
    ('z_ij', '标准化（中心化）基因型', ''),
    ('p_j, q_j', '位点 j 计数等位基因的频率及 1 − p_j', '第一章位点下标为 i；第二章 p 为 A 的频率而剂量按 a 计数'),
    ('n, m', '个体数、位点（标记）数', '第二章 n 亦为读段数'),
    ('α, α_j', '等位基因替代平均效应；标记效应', '第五章标记效应记为 β_j'),
    ('σ²_A, σ_A', '加性遗传方差与标准差', '书中亦记为 σ²_u、σ²_g、σ_a'),
    ('σ²_e', '残差方差', ''),
    ('σ²_P, σ²_G, σ²_D', '表型方差、遗传方差、显性方差', ''),
    ('h², H², h²_SNP', '狭义遗传力、广义遗传力、基于标记的遗传力', ''),
    ('λ', '方差比 σ²_e/σ²_A', '书中亦用于泊松均值、特征值、收缩权重、有效片段数'),
    ('F_i, f_ij', '近交系数、共祖系数', ''),
    ('r, r²', '预测准确度 cor(u, û) 与可靠性', '第五章亦记为 r_{a,â}、r_{α,α}'),
    ('r²（填充）', '填充剂量与真实基因型相关系数的平方', '书中亦记为 R²'),
    ('r², D, D′', '连锁不平衡度量', ''),
    ('PEV', '预测误差方差 Var(u − û)', ''),
    ('i, L', '选择强度、世代间隔', 'L 亦表示似然'),
    ('R, ΔG_y', '每世代选择响应、年遗传进展', 'R 在 MME 中亦为残差协方差阵'),
    ('d', '平均测序深度', ''),
    ('c', '位点检出率（有读段位点的比例）', '第四章亦为再缩放常数、方差衰减比'),
    ('P_e, Q', '碱基错误概率、Phred 质量值 Q = −10 log₁₀ P_e', '第三章错误率亦记为 ε'),
    ('D', '某位点的读段数据', '亦用于 LD 的 D'),
    ('k_ij, a_ij', '个体 i 位点 j 的总读段数、替代等位基因读段数', 'a_ij 亦为加性关系矩阵元素'),
    ('θ', '填充 HMM 的状态切换强度参数', '书中亦用于其他模型参数'),
    ('C(d), C₀, α', '相对成本模型 C(d) = C₀ + αd', 'α 亦为平均效应'),
    ('N_e, M_e', '有效群体大小、有效独立染色体片段数', ''),
]
ABBR = [
    ('缩写', '英文全称', '中文'),
    ('BLUE', 'best linear unbiased estimation', '最佳线性无偏估计'),
    ('BLUP', 'best linear unbiased prediction', '最佳线性无偏预测'),
    ('BV', 'breeding value', '育种值'),
    ('ddRAD', 'double-digest restriction-site associated DNA sequencing', '双酶切简化基因组测序'),
    ('DP', 'read depth', '位点读段深度'),
    ('EM', 'expectation–maximization', '期望最大化（算法）'),
    ('GBLUP', 'genomic best linear unbiased prediction', '基因组最佳线性无偏预测'),
    ('GBS', 'genotyping-by-sequencing', '简化基因组测序（测序分型）'),
    ('GEBV', 'genomic estimated breeding value', '基因组育种值'),
    ('GL', 'genotype likelihood', '基因型似然'),
    ('GP', 'genotype (posterior) probability', '基因型后验概率'),
    ('GRM', 'genomic relationship matrix', '基因组关系矩阵'),
    ('GS', 'genomic selection', '基因组选择'),
    ('HMM', 'hidden Markov model', '隐马尔可夫模型'),
    ('HWE', 'Hardy–Weinberg equilibrium', 'Hardy–Weinberg 平衡'),
    ('IBD', 'identical by descent', '同源相同'),
    ('INFO', 'imputation information score', '填充信息量分数'),
    ('KGD', '【待作者核实：英文全称】', '深度校正的 GBS 亲缘关系估计'),
    ('LD', 'linkage disequilibrium', '连锁不平衡'),
    ('LDS', 'low-depth sequencing', '低深度测序'),
    ('MAF', 'minor allele frequency', '次等位基因频率'),
    ('MAR', 'missing at random', '随机缺失'),
    ('MAS', 'marker-assisted selection', '标记辅助选择'),
    ('MCAR', 'missing completely at random', '完全随机缺失'),
    ('MME', 'mixed model equations', '混合模型方程'),
    ('MNAR', 'missing not at random', '非随机缺失'),
    ('PBLUP', 'pedigree BLUP', '系谱最佳线性无偏预测'),
    ('PCR', 'polymerase chain reaction', '聚合酶链式反应'),
    ('PEV', 'prediction error variance', '预测误差方差'),
    ('QTL', 'quantitative trait locus (loci)', '数量性状位点'),
    ('REML', 'restricted (residual) maximum likelihood', '约束最大似然'),
    ('RKHS', 'reproducing kernel Hilbert space', '再生核希尔伯特空间'),
    ('SNP', 'single nucleotide polymorphism', '单核苷酸多态性'),
    ('ssGBLUP', 'single-step GBLUP', '单步 GBLUP'),
    ('VCF', 'Variant Call Format', '变异识别格式'),
    ('WGS', 'whole-genome sequencing', '全基因组测序'),
]
# (中文, 英文, 拼音键, [检索变体])
TERMS = [
    ('半正定', 'positive semidefinite', 'ban zheng ding'),
    ('贝叶斯模型', 'Bayesian model', 'bei ye si mo xing'),
    ('比对', 'alignment (read mapping)', 'bi dui'),
    ('变异检测', 'variant calling', 'bian yi jian ce'),
    ('标记辅助选择', 'marker-assisted selection', 'biao ji fu zhu xuan ze'),
    ('标准化基因型', 'standardized genotype', 'biao zhun hua ji yin xing'),
    ('不确定性传播', 'uncertainty propagation', 'bu que ding xing chuan bo'),
    ('参考基因组', 'reference genome', 'can kao ji yin zu'),
    ('参考面板', 'reference panel', 'can kao mian ban'),
    ('参考偏倚', 'reference bias', 'can kao pian yi'),
    ('参考群体', 'reference (training) population', 'can kao qun ti'),
    ('测序深度', 'sequencing depth', 'ce xu shen du'),
    ('重组率', 'recombination rate', 'chong zu lv'),
    ('次等位基因频率', 'minor allele frequency', 'ci deng wei ji yin pin lv'),
    ('单倍型', 'haplotype', 'dan bei xing'),
    ('单步 GBLUP', 'single-step GBLUP', 'dan bu gblup', ['单步模型', 'ssGBLUP']),
    ('单核苷酸多态性', 'single nucleotide polymorphism', 'dan he gan suan duo tai xing'),
    ('等位基因频率', 'allele frequency', 'deng wei ji yin pin lv'),
    ('等位基因替代平均效应', 'average effect of allele substitution', 'deng wei ji yin ti dai'),
    ('低深度测序', 'low-depth sequencing', 'di shen du ce xu'),
    ('读段', 'sequencing read', 'du duan'),
    ('多组学', 'multi-omics', 'duo zu xue'),
    ('二项分布', 'binomial distribution', 'er xiang fen bu', ['二项模型', '二项式']),
    ('发射概率', 'emission probability', 'fa she gai lv'),
    ('泛基因组', 'pan-genome', 'fan ji yin zu'),
    ('方差组分', 'variance components', 'fang cha zu fen'),
    ('非随机缺失', 'missing not at random', 'fei sui ji que shi'),
    ('覆盖度', 'coverage', 'fu gai du'),
    ('个体模型', 'animal model', 'ge ti mo xing'),
    ('GC 含量偏倚', 'GC-content bias', 'gc han liang', ['GC 含量偏倚', 'GC 偏倚']),
    ('共祖系数', 'coancestry coefficient', 'gong zu xi shu'),
    ('固定预算', 'fixed budget', 'gu ding yu suan'),
    ('广义遗传力', 'broad-sense heritability', 'guang yi yi chuan li'),
    ('过离散', 'overdispersion', 'guo li san'),
    ('Hardy–Weinberg 平衡', 'Hardy–Weinberg equilibrium', 'ha di', ['Hardy–Weinberg', '哈迪–温伯格']),
    ('后验概率', 'posterior probability', 'hou yan gai lv'),
    ('混合模型方程', 'mixed model equations', 'hun he mo xing fang cheng'),
    ('机器学习', 'machine learning', 'ji qi xue xi'),
    ('基因型', 'genotype', 'ji yin xing'),
    ('基因型似然', 'genotype likelihood', 'ji yin xing si ran'),
    ('基因型填充', 'genotype imputation', 'ji yin xing tian chong'),
    ('基因组关系矩阵', 'genomic relationship matrix', 'ji yin zu guan xi ju zhen'),
    ('基因组选择', 'genomic selection', 'ji yin zu xuan ze'),
    ('基因组育种值', 'genomic estimated breeding value', 'ji yin zu yu zhong zhi'),
    ('加性关系矩阵', 'additive (numerator) relationship matrix', 'jia xing guan xi ju zhen'),
    ('加性遗传方差', 'additive genetic variance', 'jia xing yi chuan fang cha', ['加性方差']),
    ('加性效应', 'additive effect', 'jia xing xiao ying'),
    ('简化基因组测序', 'genotyping-by-sequencing; reduced-representation sequencing', 'jian hua ji yin zu ce xu'),
    ('交叉验证', 'cross-validation', 'jiao cha yan zheng'),
    ('截断选择', 'truncation selection', 'jie duan xuan ze'),
    ('结构变异', 'structural variant', 'jie gou bian yi'),
    ('近交系数', 'inbreeding coefficient', 'jin jiao xi shu'),
    ('可靠性', 'reliability', 'ke kao xing'),
    ('离散度', 'dispersion', 'li san du', ['离散程度']),
    ('连锁不平衡', 'linkage disequilibrium', 'lian suo bu ping heng'),
    ('联合评估', 'joint (multi-breed) evaluation', 'lian he ping gu'),
    ('岭回归', 'ridge regression', 'ling hui gui'),
    ('酶切位点', 'restriction site', 'mei qie wei dian'),
    ('孟德尔抽样', 'Mendelian sampling', 'meng de er chou yang'),
    ('名义遗传力', 'nominal heritability', 'ming yi yi chuan li'),
    ('偏差', 'bias', 'pian cha'),
    ('泊松分布', 'Poisson distribution', 'po song fen bu'),
    ('期望剂量', 'expected dosage', 'qi wang ji liang'),
    ('期望最大化算法', 'expectation–maximization algorithm', 'qi wang zui da hua', ['期望最大化', 'EM 算法']),
    ('前瞻式验证', 'forward validation', 'qian zhan shi yan zheng', ['前瞻验证', '前瞻式验证']),
    ('前向—后向算法', 'forward–backward algorithm', 'qian xiang hou xiang'),
    ('亲子鉴定', 'parentage verification', 'qin zi jian ding'),
    ('全基因组测序', 'whole-genome sequencing', 'quan ji yin zu ce xu'),
    ('上位效应', 'epistatic effect', 'shang wei xiao ying', ['上位']),
    ('深度校正 GRM', 'depth-adjusted GRM', 'shen du jiao zheng', ['深度校正 GRM', '深度校正GRM']),
    ('深度学习', 'deep learning', 'shen du xue xi'),
    ('世代间隔', 'generation interval', 'shi dai jian ge'),
    ('数量性状', 'quantitative trait', 'shu liang xing zhuang'),
    ('数量性状位点', 'quantitative trait locus', 'shu liang xing zhuang wei dian'),
    ('随机缺失', 'missing at random', 'sui ji que shi'),
    ('特征值修正', 'eigenvalue adjustment', 'te zheng zhi xiu zheng', ['特征值修正', '特征值截断']),
    ('填充精度', 'imputation accuracy', 'tian chong jing du'),
    ('同源相同', 'identical by descent', 'tong yuan xiang tong'),
    ('完全随机缺失', 'missing completely at random', 'wan quan sui ji que shi'),
    ('位点检出率', 'call rate', 'wei dian jian chu lv', ['检出率']),
    ('系谱', 'pedigree', 'xi pu'),
    ('系统性缺失', 'systematic missingness', 'xi tong xing que shi'),
    ('狭义遗传力', 'narrow-sense heritability', 'xia yi yi chuan li'),
    ('先验概率', 'prior probability', 'xian yan gai lv', ['先验']),
    ('显性效应', 'dominance effect', 'xian xing xiao ying', ['显性']),
    ('线性混合模型', 'linear mixed model', 'xian xing hun he mo xing'),
    ('选择差', 'selection differential', 'xuan ze cha'),
    ('选择强度', 'selection intensity', 'xuan ze qiang du'),
    ('选择响应', 'response to selection', 'xuan ze xiang ying'),
    ('一致率', 'concordance rate', 'yi zhi lv'),
    ('遗传进展', 'genetic gain', 'yi chuan jin zhan', ['遗传进展', '遗传增益']),
    ('遗传力', 'heritability', 'yi chuan li'),
    ('隐马尔可夫模型', 'hidden Markov model', 'yin ma er ke fu mo xing'),
    ('硬判基因型', 'hard-called genotype', 'ying pan ji yin xing', ['硬判']),
    ('有效群体大小', 'effective population size', 'you xiao qun ti da xiao', ['有效群体大小', '有效群体规模']),
    ('育种值', 'breeding value', 'yu zhong zhi'),
    ('预测能力', 'predictive ability', 'yu ce neng li'),
    ('预测误差方差', 'prediction error variance', 'yu ce wu cha fang cha'),
    ('预测准确度', 'prediction accuracy', 'yu ce zhun que du'),
    ('约束最大似然', 'restricted maximum likelihood', 'yue shu zui da si ran'),
    ('再缩放', 'rescaling', 'zai suo fang'),
    ('正则化', 'regularization', 'zheng ze hua'),
    ('置信度加权', 'confidence weighting', 'zhi xin du jia quan', ['置信度权重', '置信度加权']),
    ('质量值', 'Phred quality score', 'zhi liang zhi', ['质量值', 'Phred']),
    ('状态切换', 'state switching', 'zhuang tai qie huan'),
    ('最佳线性无偏预测', 'best linear unbiased prediction', 'zui jia xian xing wu pian yu ce'),
]


def locate():
    doc, _ = load()
    T = [ptext(p).replace('⟦', '').replace('⟧', '') for p in doc.paragraphs]
    loc, chap, sec, skip = [], None, None, False
    first_app = next(i for i, t in enumerate(T) if t.startswith('附录一'))
    for i, t in enumerate(T):
        s = t.strip()
        m = re.match(r'^第([一二三四五六])章 ', s)  # 正文章标题用半角空格；目录列表用全角空格
        if m and i < first_app:
            chap, sec = m.group(1), None
        m = re.match(r'^\W{0,3}第([一二三四五六七])节', s)
        if m and chap:
            sec = m.group(1)
        if s == '学习目标':
            skip = True
        here = None
        if i >= first_app:
            here = None
        elif chap is None:
            here = '前言' if i < 48 else None
        else:
            here = f'第{chap}章' + (f'第{sec}节' if sec else '章首')
        loc.append(None if skip else here)
        if s.startswith('关键术语：'):
            skip = False
    # 目录段（第一章第三节中的章节安排列表）照常计入
    return T, loc, first_app


def first_use(T, loc, first_app, words):
    for i in range(first_app):
        if loc[i] and any(w in T[i] for w in words):
            return loc[i]
    for i in range(first_app, len(T)):
        if any(w in T[i] for w in words):
            return '附录二'
    return '—'


if __name__ == '__main__':
    out = sys.argv[1]
    T, loc, fa = locate()
    terms = sorted(TERMS, key=lambda x: x[2])
    rows = [('中文术语', '英文', '首次出现')]
    for t in terms:
        words = t[3] if len(t) > 3 else [t[0]]
        rows.append((t[0], t[1], first_use(T, loc, fa, words)))
    json.dump([list(r) for r in SYM], open(os.path.join(out, 'sym.json'), 'w'), ensure_ascii=False)
    json.dump([list(r) for r in ABBR], open(os.path.join(out, 'abbr.json'), 'w'), ensure_ascii=False)
    json.dump([list(r) for r in rows], open(os.path.join(out, 'terms.json'), 'w'), ensure_ascii=False)
    print(len(SYM) - 1, len(ABBR) - 1, len(rows) - 1)
    for r in rows[1:]:
        print(' | '.join(r))
