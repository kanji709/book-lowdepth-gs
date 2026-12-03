# 使用 SimGBS.jl (Kang et al., 2025, BMC Bioinformatics) 生成本书案例数据
# 步骤与 SimGBS.GBS() 一致（酶切 -> 群体 -> 变异抽样 -> 单倍型 -> 读段深度），
# 但不写出 FASTQ，而是直接输出每个 GBS 片段的读段深度与真实单倍型，供下游统计分析使用。
using SimGBS, Random, DelimitedFiles, Distributions, StatsBase
Random.seed!(20251115)

const OUT = ARGS[1]
const GENOME = ARGS[2]
mkpath(OUT)

# ---------- Step 1: 绵羊 24–26 号染色体 ApeKI 虚拟酶切，片段 65–195 bp
re = [SimGBS.ApeKI]
useChr = [1, 2, 3]
digestGenome(GENOME, re, useChr, Array{Float64}(undef, 0), 65, 195, 1_000_000, false, false)

# ---------- Step 2: 群体结构（历史群体 + 用户系谱 gene-drop）
nS0, nD0, nG1, nG2 = 20, 400, 2000, 300
n0 = nS0 + nD0
ped = zeros(Int, n0 + nG1 + nG2, 3)
for i in 1:n0; ped[i, :] = [i, 0, 0]; end                       # G0：来自历史群体
for i in 1:nG1                                                  # G1：20 公 × 400 母
    id = n0 + i; ped[id, :] = [id, rand(1:nS0), rand(nS0+1:n0)]
end
g1 = collect(n0+1:n0+nG1)
g1sires = sample(g1, 30, replace=false)
g1dams = setdiff(g1, g1sires)
for i in 1:nG2                                                  # G2：G1 中 30 头公畜 × 其他 G1 个体
    id = n0 + nG1 + i; ped[id, :] = [id, rand(g1sires), rand(g1dams)]
end
pedfile = joinpath(OUT, "sim.ped")
writedlm(pedfile, ped, '\t')
definePopulation(100, 500, 20, 50, 1, 500, Array{Float64}(undef, 0), true, pedfile, false)

# ---------- Step 3: 变异抽样与单倍型（与 SimGBS.GBS() 步骤 1.1–1.7 相同）
totalQTL = 300
winSize = 1_000_000
qtlPos = SimGBS.sampleQTLPosition(totalQTL)
qtlAF = SimGBS.sampleAlleleFrequency(length.(qtlPos), 0.5, 0.03)
snpPos = SimGBS.sampleSNPPosition(0, winSize, -6.6, 0.001)
GF = SimGBS.GBSFrag
nchr = SimGBS.numChr
numFrag = [length(findall(x -> x == useChr[c], GF.chr)) for c = 1:nchr]
snpGBS = Vector{Vector{Int}}(); hapSize = Int[]; fragSNP = Int[]
for c = 1:nchr
    chr = findall(x -> x == useChr[c], GF.chr)
    starts = GF.pos[chr]; len = GF.len[chr]; ends = starts + len .- 1
    sel = [findall((snpPos[c] .< ends[t]) .& (snpPos[c] .> starts[t])) for t = 1:numFrag[c]]
    fsel = findall(x -> x != [], sel)
    push!(snpGBS, reduce(vcat, sel[fsel]))
    append!(hapSize, length.(sel)[fsel])
    append!(fragSNP, fsel .+ [0; cumsum(numFrag)][c])
    println("CHR $c: $(sum(length.(sel)[fsel])) SNPs on $(length(fsel)) GBS fragments")
end
snpPos = [snpPos[c][snpGBS[c]] for c = 1:nchr]
numSNP = length.(snpPos)
snpAF = SimGBS.sampleAlleleFrequency(numSNP, 0.5, 0.03)
SimGBS.makeFounderQTL(SimGBS.founders, qtlAF)
SimGBS.makeFounderSNPs(SimGBS.founders, snpAF)
SimGBS.fillHaplotypes(SimGBS.ind, SimGBS.founders, nchr, useChr, snpPos, qtlPos)
haps = SimGBS.getHaplotypes(SimGBS.ind)          # 2N x (1+M)，第一列为 ID
qtl = SimGBS.getQTLGenotypes(SimGBS.ind)         # N x (1+Q)
N = length(SimGBS.ind)
write(joinpath(OUT, "haps.u8"), UInt8.(haps[:, 2:end]'))       # 按列主序：M x 2N
write(joinpath(OUT, "qtl.u8"), UInt8.(qtl[:, 2:end]'))
writedlm(joinpath(OUT, "snpinfo.txt"),
    [reduce(vcat, [fill(c, numSNP[c]) for c = 1:nchr]) reduce(vcat, snpPos) SimGBS.rep(collect(1:length(fragSNP)), hapSize)])
writedlm(joinpath(OUT, "frags.txt"), [GF.chr[fragSNP] GF.pos[fragSNP] GF.len[fragSNP]])
writedlm(joinpath(OUT, "dims.txt"), [N sum(numSNP) length(fragSNP) totalQTL])
println("INFO: N=$N, SNP=$(sum(numSNP)), fragments=$(length(fragSNP))")

# 0.1× 时 Gamma(meanDepth/11, 11) 会抽到恰好为 0 的片段期望深度，SimGBS 0.1.8 的 NegativeBinomial(0, 0.5) 因 r = 0 报错。
# 这里在 SimGBS 模块内逐字复制 sampleReadDepth，仅把该行改为“期望深度为 0 则读段数为 0”（r → 0 时负二项分布退化为 0 点分布，数学上等价）。
# 原六个深度不含 0 值（否则原脚本即报错），因此改动只影响新增深度。
let src = replace(read(joinpath(pkgdir(SimGBS), "src", "gbs.jl"), String), "\r\n" => "\n")   # 源文件为 CRLF 行尾
    i0 = findfirst("function sampleReadDepth(", src)[1]
    i1 = findnext("\n    depthMat\nend", src, i0)[end]
    f = replace(src[i0:i1], "function sampleReadDepth(" => "function sampleReadDepthSafe(",
        "rand(NegativeBinomial(depthRaw[i, j], 0.5))" => "(depthRaw[i, j] > 0 ? rand(NegativeBinomial(depthRaw[i, j], 0.5)) : 0)")
    occursin("sampleReadDepthSafe", f) && occursin("depthRaw[i, j] > 0", f) || error("patch failed")
    Core.eval(SimGBS, Meta.parse(f))
end

# ---------- Step 4: 各测序深度下的 GBS 读段深度（SimGBS 经验深度模型，每泳道 192 样本）
for (k, d) in enumerate([0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 0.1, 0.25])
    k <= 6 && isfile(joinpath(OUT, "depth_$(d)_rep2.u16")) && continue   # 原六个深度已生成（每个深度单独设种子，跳过不影响其余）   # 追加 0.1×、0.25×（k=7、8），前六个深度的种子与原脚本相同
    for rep in 1:2
        Random.seed!(1000 * k + rep)
        D = Array{UInt16}(undef, N, length(fragSNP))
        for lane in 1:ceil(Int, N / 192)
            idx = (192*(lane-1)+1):min(192*lane, N)
            D[idx, :] = UInt16.(min.((k <= 6 ? SimGBS.sampleReadDepth : SimGBS.sampleReadDepthSafe)(length(fragSNP), length(idx), d), 65535))
        end
        write(joinpath(OUT, "depth_$(d)_rep$(rep).u16"), Matrix(D'))
        println("depth $d rep $rep: mean $(round(mean(D), digits=3)), call rate $(round(mean(D .> 0), digits=3))")
    end
end
println("SIMGBS DONE")
