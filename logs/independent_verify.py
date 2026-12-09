import sys
from math import isqrt
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"C:\Users\Public\goldbach-check")
import check

def isp(n):
    if n < 2: return False
    if n % 2 == 0: return n == 2
    d = 3
    while d <= isqrt(n):
        if n % d == 0: return False
        d += 2
    return True

def trial_min_p(n):
    if n % 2 == 0 and isp(n // 2) and n // 2 == 2: return 2
    for p in range(3, n // 2 + 1, 2):
        if isp(p) and isp(n - p): return p
    return None

mp, arg = 0, []
bad = 0
for n in range(4, 100001, 2):
    p = trial_min_p(n)
    if p is None: bad += 1; continue
    q = n - p
    assert isp(q) and q >= p, (n, p, q)
    if p > mp: mp, arg = p, [n]
    elif p == mp: arg.append(n)
print("independent trial-division check: missing evens =", bad)
print("independent max of minimal p =", mp, "at", arg)

# 细看 63274：293 + ? ，并列出 293 之前所有候选素数为何不行
n = 63274
print("63274 - 293 =", n - 293, "isprime:", isp(n - 293))
print("2,3,5,...,293 中质数个数：", sum(1 for x in range(2, 294) if isp(x)))
print("293<=sqrt(63274)?", 293 <= isqrt(n), "（所以不能用“小素数只到 sqrt(n)”来省，必须扫到 n/2）")

# 用脚本自己的筛数组反向核对分布计数之和
txt = open(r"C:\Users\Public\goldbach-check\logs\limit-100000.txt", encoding="utf-8").read()
dist_line = [l for l in txt.splitlines() if l.strip().startswith("各最小素数")][0]
pairs = [tuple(map(int, x.strip().split(":"))) for x in dist_line.split("：", 1)[1].split(",")]
print("distribution entries:", len(pairs), "sum of counts =", sum(c for _, c in pairs), "max p in dist =", max(p for p, _ in pairs))
print("check.py version:", check.DEFAULT_LIMIT, "OK")
