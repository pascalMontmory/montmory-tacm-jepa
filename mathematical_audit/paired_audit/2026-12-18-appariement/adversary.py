for d in (1.5, 1):
    x,y = -0.5,d+0.5
    assert x-0.5 <= -1 and y-0.5 >= 1
    print("observed",d,"true",y-x,"score at endpoints",x-0.5,y-0.5)
# Two identical observed/true negatives, one positive. Constant -1.
points = [0, 0, 0]
score = [-1] * 3
edges = sum(abs(x-points[2]) < 2 for x in points[:2])
bad = sum(s > -1 for s in score[:2]) + (score[2] < 1)
assert (edges, bad) == (2, 1)
print(f"shared positive: {edges} edges, {bad} violation")
