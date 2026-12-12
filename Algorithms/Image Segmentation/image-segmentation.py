image = [[10, 11, 80, 82], [9, 12, 79, 83], [10, 10, 81, 84]]
threshold = 5
rows, cols = len(image), len(image[0])
parent = {(r, c): (r, c) for r in range(rows) for c in range(cols)}

def find(p):
    if parent[p] != p:
        parent[p] = find(parent[p])
    return parent[p]

for r in range(rows):
    for c in range(cols):
        for nr, nc in [(r + 1, c), (r, c + 1)]:
            if nr < rows and nc < cols and abs(image[r][c] - image[nr][nc]) <= threshold:
                parent[find((r, c))] = find((nr, nc))

labels, result = {}, []
for r in range(rows):
    row = []
    for c in range(cols):
        p = find((r, c))
        labels.setdefault(p, len(labels) + 1)
        row.append(labels[p])
    result.append(row)

for row in result:
    print(row)
