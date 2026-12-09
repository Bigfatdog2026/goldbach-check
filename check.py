"""哥德巴赫猜想小自测：用纯标准库逐个检查偶数能不能写成两个素数之和。

用法：
    python check.py                      # 默认检查 4..100000 的所有偶数
    python check.py --limit 1000000      # 换一个上限
    python check.py --check-small        # 只跑手算的小偶数校验
    python check.py --check-small --limit 100000   # 两样都跑
    python check.py --limit 1000000      # 跑一百万：实测 499999 个偶数全部找到分解，最大最小素数 p = 523（见 result.md）
"""

from __future__ import annotations

import argparse
import sys
import time
from math import isqrt

DEFAULT_LIMIT = 100_000

# 手算的校验样例：偶数 -> (最小的素数 p, 另一个素数 q)，要求 p <= q
SMALL_CASES: dict[int, tuple[int, int]] = {
    4: (2, 2),
    6: (3, 3),
    8: (3, 5),
    10: (3, 7),
    12: (5, 7),
    14: (3, 11),
    16: (3, 13),
    20: (3, 17),
    100: (3, 97),
    1000: (3, 997),
}


def sieve(limit: int) -> bytearray:
    """埃拉托色尼筛。返回 bytearray，下标 i 为 1 表示 i 是素数。"""
    is_prime = bytearray(b"\x01") * (limit + 1)
    if limit >= 0:
        is_prime[0] = 0
    if limit >= 1:
        is_prime[1] = 0
    for i in range(2, isqrt(limit) + 1):
        if is_prime[i]:
            start = i * i
            count = (limit - start) // i + 1
            is_prime[start : limit + 1 : i] = b"\x00" * count
    return is_prime


def primes_up_to(limit: int, is_prime: bytearray) -> list[int]:
    return [i for i in range(2, limit + 1) if is_prime[i]]


def minimal_prime_pair(n: int, is_prime: bytearray, primes: list[int]) -> tuple[int, int] | None:
    """把偶数 n 写成 p + q（p、q 都是素数），返回 p 最小的那一对；找不到返回 None。"""
    half = n // 2
    for p in primes:
        if p > half:
            break
        q = n - p
        if is_prime[q]:
            return p, q
    return None


def run_check_small() -> bool:
    top = max(SMALL_CASES)
    is_prime = sieve(top)
    primes = primes_up_to(top, is_prime)
    print(f"手算小偶数校验（筛到 {top}）：")
    print("   偶数 = 最小素数 p + 另一个素数 q")
    all_ok = True
    for n, (want_p, want_q) in SMALL_CASES.items():
        pair = minimal_prime_pair(n, is_prime, primes)
        if pair is None:
            print(f"  {n:>5} = 找不到素数对   [FAIL]")
            all_ok = False
            continue
        p, q = pair
        ok = (p, q) == (want_p, want_q)
        all_ok = all_ok and ok
        mark = "OK" if ok else f"FAIL，手算应为 {want_p}+{want_q}"
        print(f"  {n:>5} = {p:>3} + {q:<3}   [{mark}]")
    print(f"共校验 {len(SMALL_CASES)} 个偶数：" + ("全部与手算一致。" if all_ok else "有不一致！"))
    return all_ok


def run_range(limit: int) -> bool:
    """检查 4..limit 之间所有偶数，返回是否全部找到分解。"""
    if limit < 4:
        print("上限至少得是 4，才有偶数可查。")
        return False

    t0 = time.perf_counter()
    is_prime = sieve(limit)
    primes = primes_up_to(limit, is_prime)
    t1 = time.perf_counter()

    evens = range(4, limit + 1, 2)
    processed = 0
    missing: list[int] = []
    max_p = 0
    max_examples: list[int] = []
    dist: dict[int, int] = {}

    for n in evens:
        processed += 1
        pair = minimal_prime_pair(n, is_prime, primes)
        if pair is None:
            missing.append(n)
            continue
        p = pair[0]
        dist[p] = dist.get(p, 0) + 1
        if p > max_p:
            max_p = p
            max_examples = [n]
        elif p == max_p:
            max_examples.append(n)
    t2 = time.perf_counter()

    total_even = processed
    ok_count = total_even - len(missing)
    print(f"上限 N = {limit}")
    print(f"埃氏筛得到 <= N 的素数：{len(primes)} 个（筛法用时 {t1 - t0:.4f} 秒）")
    print(f"处理的偶数个数：{processed}（从 4 到 {evens[-1]}，步长 2）")
    print(f"成功写成两个素数之和的偶数：{ok_count} 个")
    if missing:
        print(f"找不到分解的偶数：{len(missing)} 个 -> {missing}")
    else:
        print("找不到分解的偶数：无（每个偶数都找到了）")
    if max_p:
        print(f"最少素数对中最大的那个小素数 p：{max_p}")
        print(f"  取到这个最大值的偶数共 {len(max_examples)} 个，最大的是 {max_examples[-1]}")
        preview = ", ".join(str(x) for x in max_examples[:10])
        tail = " ..." if len(max_examples) > 10 else ""
        print(f"  例如最小素数 p = {max_p} 的偶数：{preview}{tail}")
        print("  各最小素数 p 出现的次数：" + ", ".join(f"{p}:{c}" for p, c in sorted(dist.items())))
    print(f"查找用时：{t2 - t1:.4f} 秒")
    print(f"总耗时：{t2 - t0:.4f} 秒")
    return not missing


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="哥德巴赫猜想小自测：逐个偶数找最小素数对（纯标准库）。")
    parser.add_argument("--limit", type=int, default=None, help=f"检查 <= N 的偶数，默认 {DEFAULT_LIMIT}")
    parser.add_argument("--check-small", action="store_true", help="先跑 4,6,8,...,1000 的手算校验")
    args = parser.parse_args(argv)

    if args.check_small:
        # 输出顺序跟着题目给的手算顺序走（SMALL_CASES 就是按这个顺序写的）
        ok_small = run_check_small()
        if args.limit is None:
            return 0 if ok_small else 1
        print()
    else:
        ok_small = True

    ok_range = run_range(args.limit if args.limit is not None else DEFAULT_LIMIT)
    return 0 if (ok_small and ok_range) else 1


if __name__ == "__main__":
    sys.exit(main())
