"""核对：书中引用模拟结果的小数是否能在 results.json / results_extra.json（含各重复均值、按位数四舍五入）中找到。
python3 tools/numcheck.py 起 止 [起 止 ...]   只看含“模拟/本书/案例/results”等字样的句子；输出未命中的数，供人工复核（派生值需另行复算）。"""
import json, re, subprocess, sys, collections
import numpy as np


def walk(o, acc):
    if isinstance(o, dict):
        for v in o.values():
            walk(v, acc)
    elif isinstance(o, list):
        for v in o:
            walk(v, acc)
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        acc.append(float(o))


vals = []
for f in ['模拟案例_SimGBS/results.json', '模拟案例_SimGBS/extra/results_extra.json']:
    r = json.load(open(f))
    walk(r, vals)
    g = collections.defaultdict(list)
    for x in r.get('imp', []):
        for k, v in x.items():
            if isinstance(v, (int, float)) and k != 'rep':
                g[(x['depth'], x['method'], k)].append(v)
    vals += [float(np.mean(v)) for v in g.values()]
S = set()
for v in vals:
    for d in (2, 3, 4):
        S.add(round(abs(v), d))
KEY = re.compile(r'模拟|本书|案例|results|本章第|第[三四五]章第[二四五]节|表 [345]\.|图 [345]\.')
a = sys.argv[1:]
for i in range(0, len(a), 2):
    out = subprocess.run(['python3', 'tools/paras.py', 'dump', a[i], a[i + 1]], capture_output=True, text=True).stdout
    for l in out.splitlines():
        m0 = re.match(r'\[(\d+)\]', l)
        if not m0:
            continue
        for s in re.split(r'(?<=[。；])', l):
            if not KEY.search(s):
                continue
            for m in re.finditer(r'(?<![\d.])−?\d\.\d{2,4}(?![\d])', s):
                t = m.group(0).replace('−', '-')
                d = len(t.split('.')[1])
                if round(abs(float(t)), d) not in S:
                    print(m0.group(1), t, s[max(0, m.start() - 30):m.end() + 12])
