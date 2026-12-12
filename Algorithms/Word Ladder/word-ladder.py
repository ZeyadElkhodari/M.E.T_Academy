from collections import deque

words = {"hot", "dot", "dog", "lot", "log", "cog"}
start, target = "hit", "cog"
queue, previous = deque([start]), {start: None}

while queue:
    word = queue.popleft()
    if word == target:
        break
    for nxt in words - previous.keys():
        if sum(a != b for a, b in zip(word, nxt)) == 1:
            previous[nxt] = word
            queue.append(nxt)

path, word = [], target
while word in previous:
    path.append(word)
    word = previous[word]
print("Path:", path[::-1] if path and path[-1] == start else "Not found")
