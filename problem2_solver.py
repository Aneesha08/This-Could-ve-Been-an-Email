import math
from math import isqrt, prod


a = [104, 128, 135, 139, 150, 153, 162, 168, 195, 198]
b = [9, 8, 7, 7, 6, 6, 5, 2, 1, 1]
R2 = 68644


def value(x):
    return sum(ai * xi for ai, xi in zip(a, x))


def weight(x):
    return sum(bi * xi * xi for bi, xi in zip(b, x))


def greedy(alpha, beta, limit):
    x = [0] * len(alpha)
    used = 0
    while True:
        best = -1
        pick = None
        for i in range(len(alpha)):
            extra = beta[i] * (2 * x[i] + 1)
            if used + extra <= limit and alpha[i] / extra > best:
                best = alpha[i] / extra
                pick = i
        if pick is None:
            break
        used += beta[pick] * (2 * x[pick] + 1)
        x[pick] += 1
    return x


R = math.sqrt(R2)
s = sum(ai * ai / bi for ai, bi in zip(a, b))
real_x = [R * ai / (bi * math.sqrt(s)) for ai, bi in zip(a, b)]
real_best = R * math.sqrt(s)

greedy_x = greedy(a, b, R2)
greedy_best = value(greedy_x)

bounds = [isqrt(R2 // bi) for bi in b]
brute_force_count = prod(m + 1 for m in bounds)

order = sorted(range(10), key=lambda i: a[i] / math.sqrt(b[i]), reverse=True)
ao = [a[i] for i in order]
bo = [b[i] for i in order]
start = greedy(ao, bo, R2)
best_value = sum(ai * xi for ai, xi in zip(ao, start))
best_sol = start[:]
full_assignments = 0
nodes = 0


def relax(level, left):
    if left < 0:
        return float("-inf")
    return math.sqrt(left * sum(ao[i] * ao[i] / bo[i] for i in range(level, 10)))


def dfs(level, used, total, cur):
    global best_value, best_sol, full_assignments, nodes
    nodes += 1

    if total + relax(level, R2 - used) < best_value:
        return

    if level == 10:
        full_assignments += 1
        if total > best_value:
            best_value = total
            best_sol = cur[:]
        return

    left = R2 - used
    max_x = isqrt(left // bo[level])
    target = math.sqrt(left) * ao[level] / (
        bo[level] * math.sqrt(sum(ao[i] * ao[i] / bo[i] for i in range(level, 10)))
    )
    choices = list(range(max_x + 1))
    choices.sort(key=lambda x: (abs(x - target), -x))

    for x in choices:
        cur.append(x)
        dfs(level + 1, used + bo[level] * x * x, total + ao[level] * x, cur)
        cur.pop()


dfs(0, 0, 0, [])

answer = [0] * 10
for i, pos in enumerate(order):
    answer[pos] = best_sol[i]

print("Real-valued upper bound:", round(real_best, 6))
print("Real-valued solution:", [round(x, 3) for x in real_x])
print()
print("Greedy lower bound:", greedy_best)
print("Greedy solution:", greedy_x)
print()
print("Largest possible value of each variable:", bounds)
print("Brute-force search count:", brute_force_count)
print()
print("Exact integer maximum:", best_value)
print("Best integer solution:", answer)
print("Constraint used:", weight(answer))
print("Complete assignments visited:", full_assignments)
print("Total search nodes:", nodes)
print("Search order (1-based):", [i + 1 for i in order])
print()
print("Good general strategies:")
print("1. Start with a greedy feasible solution for a strong lower bound.")
print("2. Search variables with larger alpha_i / sqrt(beta_i) first.")
print("3. Use the real-valued relaxation to prune.")
print("4. Try values near the relaxed real solution first.")
