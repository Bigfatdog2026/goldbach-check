import sys
from math import isqrt
sys.stdout.reconfigure(encoding="utf-8")

def isp(n:int)->bool:
    if n<2: return False
    if n%2==0: return n==2
    if n%3==0: return n==3
    d=5
    while d*d<=n:
        if n%d==0 or n%(d+2)==0: return False
        d+=6
    return True

MAX=1000000
# 独立方法：不调用 check.py 的任何函数，自己用 6k±1 试除生成素数表
primes=[q for q in range(2, MAX+1) if isp(q)]
print("independent primes <= 1e6:", len(primes), "last:", primes[-1])
mx=0; args=[]
missing=0
for n in range(4, MAX+1, 2):
    ok=False
    for p in primes:
        if p>n//2: break
        if isp(n-p):
            ok=True
            if p>mx: mx=p; args=[n]
            elif p==mx: args.append(n)
            break
    if not ok: missing+=1
print("missing:", missing)
print("max minimal prime p:", mx, "at evens:", args)
for n in args:
    print(f"  {n} = {mx} + {n-mx}; partner prime? {isp(n-mx)}")
print("523 is prime?", isp(523), "| sqrt(503222)=%.2f" % (isqrt(503222),))
# 列出 523 之前的所有候选素数 p（都应失败），以及每个的 n-p
small=[p for p in primes if p<523]
print("smaller candidate primes count:", len(small), "largest:", small[-1])
print("all smaller fail:", all(not isp(503222-p) for p in small), "| 503222-p for p=2:", 503222-2)
