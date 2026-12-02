"""生成 docs/索引词表.md：python3 docs/t4_index.py
词条 = 附录三术语表（docs/t2_terms.py 的 TERMS）+ 下列补充词条；
“所在章节”= 该词在正文（含附录二）中出现次数最多的至多 3 个节（按出现先后排列），并标出首次出现节。"""
import os, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2_terms import TERMS, locate  # noqa: E402

EXTRA = [
    ('Beagle', 'Beagle'), ('IMPUTE', 'IMPUTE', ['IMPUTE', 'Impute']), ('STITCH', 'STITCH'), ('GLIMPSE', 'GLIMPSE'),
    ('QUILT', 'QUILT'), ('Minimac4', 'Minimac4'), ('FImpute', 'FImpute'), ('AlphaImpute', 'AlphaImpute'),
    ('SimGBS', 'SimGBS'), ('GATK', 'GATK'), ('bcftools', 'bcftools', ['bcftools', 'BCFtools']), ('ANGSD', 'ANGSD'),
    ('BWA', 'BWA'), ('DeepVariant', 'DeepVariant'), ('PLINK', 'PLINK'), ('BGLR', 'BGLR'), ('AlphaSimR', 'AlphaSimR'),
    ('TASSEL', 'TASSEL'), ('Stacks', 'Stacks'), ('VanRaden 公式', 'VanRaden formula', ['VanRaden']),
    ('KGD 方法', 'KGD', ['KGD']), ('GBLUP', 'genomic BLUP', ['GBLUP']), ('SNP-BLUP', 'SNP-BLUP'),
    ('单步法', 'single-step method', ['ssGBLUP', '单步']), ('BayesA', 'BayesA'), ('BayesB', 'BayesB'),
    ('BayesCπ', 'BayesCπ'), ('BayesR', 'BayesR'), ('RKHS 回归', 'RKHS regression', ['RKHS']),
    ('随机森林', 'random forest'), ('支持向量回归', 'support vector regression', ['支持向量', 'SVR']),
    ('卷积神经网络', 'convolutional neural network', ['卷积神经网络', 'CNN']), ('核岭回归', 'kernel ridge regression'),
    ('Li–Stephens 模型', 'Li–Stephens model', ['Li–Stephens', 'Li-Stephens']),
    ('位置 Burrows–Wheeler 变换', 'positional Burrows–Wheeler transform', ['PBWT']),
    ('SNP 芯片', 'SNP array', ['SNP 芯片', '芯片']), ('低密度芯片', 'low-density array', ['低密度']),
    ('低覆盖全基因组测序', 'low-coverage whole-genome sequencing', ['低覆盖全基因组测序', '低覆盖 WGS']),
    ('靶向捕获', 'targeted capture'), ('双酶切', 'double digest', ['双酶', 'ddRAD']),
    ('限制性内切酶', 'restriction enzyme', ['限制性酶', '限制性内切酶']), ('片段筛选', 'size selection'),
    ('PCR 重复', 'PCR duplicate'), ('PCR 扩增偏倚', 'PCR amplification bias', ['PCR 扩增']),
    ('重复序列', 'repetitive sequence'), ('比对空洞', 'mapping gap'), ('测序平台', 'sequencing platform'),
    ('长读长测序', 'long-read sequencing', ['长读长']), ('纳米孔测序', 'nanopore sequencing', ['纳米孔']),
    ('图基因组', 'graph genome'), ('质量控制', 'quality control'), ('碱基质量', 'base quality'),
    ('VCF 格式', 'Variant Call Format', ['VCF']), ('剂量（DS）字段', 'dosage field', ['DS']),
    ('基因型概率矩阵', 'genotype probability matrix', ['GP 矩阵', '概率矩阵']),
    ('杂合子漏检', 'heterozygote undercalling', ['杂合', '漏检']), ('读段比例', 'read allele fraction', ['读段比例']),
    ('缺失率', 'missing rate'), ('方差收缩', 'variance shrinkage', ['方差收缩', '方差衰减']),
    ('协方差扭曲', 'covariance distortion', ['协方差扭曲', '协方差畸变']),
    ('概率 GRM', 'probabilistic GRM', ['概率 GRM']), ('贝叶斯 GRM', 'Bayesian GRM', ['贝叶斯 GRM']),
    ('加权 GRM', 'weighted GRM', ['加权 GRM']), ('Berkson 型误差', 'Berkson error', ['Berkson']),
    ('经典型误差', 'classical measurement error', ['经典误差', '经典型']), ('谱正则化', 'spectral regularization'),
    ('收缩估计', 'shrinkage estimation', ['收缩估计', '收缩']), ('岭型正则化', 'ridge-type regularization', ['岭型']),
    ('对角元', 'diagonal element'), ('非对角元', 'off-diagonal element'), ('回归系数', 'regression coefficient'),
    ('信息熵', 'entropy', ['熵']), ('稀有变异', 'rare variant', ['稀有变异', '低频变异']),
    ('剂量相关', 'dosage correlation', ['剂量相关']), ('INFO 分数', 'INFO score', ['INFO']),
    ('参考面板规模', 'reference panel size', ['参考面板规模']), ('训练群', 'training population', ['训练群', '训练群体']),
    ('验证群', 'validation population', ['验证群']), ('信息泄漏', 'information leakage', ['泄漏']),
    ('年度遗传进展', 'annual genetic gain', ['年度遗传进展', '年遗传进展']), ('成本模型', 'cost model', ['成本模型']),
    ('选择途径', 'selection pathway', ['选择途径']), ('多代选择', 'multi-generation selection', ['多代']),
    ('近交增量', 'rate of inbreeding', ['近交增量']), ('系谱重建', 'pedigree reconstruction'),
    ('排除法', 'exclusion method', ['排除法']), ('似然比', 'likelihood ratio', ['似然比']),
    ('多倍体', 'polyploid'), ('自交系', 'inbred line'), ('杂交种', 'hybrid'), ('牧草', 'forage'),
    ('作物育种', 'crop breeding', ['作物']), ('肉牛', 'beef cattle'), ('绵羊', 'sheep'), ('奶牛', 'dairy cattle'),
    ('基因型×环境互作', 'genotype-by-environment interaction', ['G×E', '基因型×环境']),
    ('反应规范模型', 'reaction norm model', ['反应规范']), ('多环境试验', 'multi-environment trial', ['多环境']),
    ('转录组', 'transcriptome'), ('表观组', 'epigenome', ['表观']), ('联邦学习', 'federated learning'),
    ('FAIR 原则', 'FAIR principles', ['FAIR']), ('Snakemake', 'Snakemake'), ('Nextflow', 'Nextflow'),
    ('容器化', 'containerization', ['容器']), ('版本控制', 'version control'), ('可重复性', 'reproducibility', ['可重复', '可重现']),
    ('数据标准化', 'data standardization'), ('数据治理', 'data governance'), ('元数据', 'metadata'),
    ('名古屋议定书', 'Nagoya Protocol'), ('育种规划', 'breeding program design', ['育种方案', '育种规划']),
    ('有效染色体片段数', 'number of effective chromosome segments', ['有效染色体片段', 'Me']),
    ('解析近似', 'deterministic approximation', ['解析近似']), ('模拟验证', 'simulation study', ['模拟']),
    ('真实基因型', 'true genotype'), ('均值场', 'mean-field approximation', ['均值场']),
    ('Gibbs 抽样', 'Gibbs sampling', ['Gibbs']), ('MCMC', 'Markov chain Monte Carlo', ['MCMC']),
    ('先验分布', 'prior distribution', ['先验分布']), ('后验均值', 'posterior mean'),
    ('马尔可夫链', 'Markov chain'), ('碱基错误率', 'base error rate', ['错误率']),
]


def main():
    T, loc, fa = locate()
    appx_end = next(i for i, t in enumerate(T) if t.startswith('附录三'))
    secs = [(loc[i] if i < fa else ('附录二' if i < appx_end else None)) for i in range(len(T))]
    entries = [(t[0], t[1], t[2] if len(t) > 3 else None, t[3] if len(t) > 3 else [t[0]]) for t in TERMS]
    entries = [(c, e, w) for c, e, _, w in entries]
    for x in EXTRA:
        entries.append((x[0], x[1], x[2] if len(x) > 2 else [x[0]]))
    seen, rows = set(), []
    for cn, en, words in entries:
        if cn in seen:
            continue
        seen.add(cn)
        cnt, first = Counter(), None
        for i, t in enumerate(T):
            s = secs[i]
            if not s:
                continue
            n = sum(t.count(w) for w in words)
            if n:
                cnt[s] += n
                first = first or s
        if not cnt:
            continue
        top = [s for s, _ in cnt.most_common(3)]
        order = sorted(set(top + [first]), key=lambda s: next(i for i in range(len(T)) if secs[i] == s))
        rows.append((cn, en, '；'.join(order), first))
    rows.sort(key=lambda r: r[0].encode('gb18030'))  # GB18030 编码顺序近似拼音序（一级汉字）
    out = ['# 索引词表（供出版社编制索引用）', '',
           '【草稿，待作者审定】夜间 agent 生成（docs/t4_index.py）。词条为附录三术语表与补充词条，共 %d 条。' % len(rows),
           '“所在章节”为该词在正文与附录二中出现最多的至多 3 个节及首次出现节（字面检索，未做语义判断）；'
           '排序按 GB18030 编码，近似汉语拼音序，拉丁字母开头的词条在前。书稿中未添加索引。', '',
           '| 词条 | 英文 | 所在章节 |', '|---|---|---|']
    for cn, en, where, _ in rows:
        out.append(f'| {cn} | {en} | {where} |')
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '索引词表.md'), 'w', encoding='utf8').write('\n'.join(out) + '\n')
    print(len(rows))


if __name__ == '__main__':
    main()
