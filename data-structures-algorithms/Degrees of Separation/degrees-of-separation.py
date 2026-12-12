from collections import deque

graph = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"],
         "D": ["B", "C", "E"], "E": ["D"]}
start, target = "A", "E"
queue, previous = deque([start]), {start: None}

while queue:
    person = queue.popleft()
    if person == target:
        break
    for friend in graph[person]:
        if friend not in previous:
            previous[friend] = person
            queue.append(friend)

path, person = [], target
while person in previous:
    path.append(person)
    person = previous[person]
print("Path:", path[::-1] if path and path[-1] == start else "Not found")
