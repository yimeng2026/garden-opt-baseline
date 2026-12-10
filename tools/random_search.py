# -*- coding: utf-8 -*-
"""同预算随机搜索基线生成器（K1）。

规则（文档第 16-17 篇的准入线）：任何「我们的优化方法找到了更好的 X」主张，
必须附**同评估预算**的随机搜索对照曲线——预算不同就没有可比性。

本工具生成确定性的随机候选点序列（同种子可复现），供外协/评测方按同一目标函数
评估后画出 best-so-far 曲线。它不评估目标函数（目标函数属被审方声明），
只保证「预算对齐」这个最容易被作弊的口径。
"""
import argparse
import json
import random
import json
import sys


def random_points(space, budget, seed):
    rng = random.Random(seed)
    pts = []
    for _ in range(budget):
        pt = {}
        for name, (lo, hi) in space.items():
            if isinstance(lo, int) and isinstance(hi, int):
                pt[name] = rng.randint(lo, hi)
            else:
                pt[name] = round(rng.uniform(lo, hi), 9)
        pts.append(pt)
    return pts


def selftest():
    space = {"x": (-5.0, 5.0), "n_layers": (1, 4)}
    a = random_points(space, 50, seed=123)
    b = random_points(space, 50, seed=123)
    assert a == b, "同种子必须可复现"
    assert len(a) == 50
    for p in a:
        assert -5.0 <= p["x"] <= 5.0 and 1 <= p["n_layers"] <= 4, p
    print("selftest OK: %d 点全部在界内且同种子可复现" % len(a))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        selftest()
        sys.exit(0)
    ap = argparse.ArgumentParser()
    ap.add_argument("--space", required=True,
                    help='搜索空间 JSON：{"x": [lo, hi], ...}')
    ap.add_argument("--budget", type=int, required=True, help="评估预算（必须与被审主张一致）")
    ap.add_argument("--seed", type=int, required=True)
    a = ap.parse_args()
    space = json.loads(a.space)
    pts = random_points(space, a.budget, a.seed)
    print(json.dumps({"budget": a.budget, "seed": a.seed, "points": pts},
                     ensure_ascii=False, indent=1))
