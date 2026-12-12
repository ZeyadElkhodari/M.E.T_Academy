from collections import deque

courses = {"Programming": [], "Math": [], "Data Structures": ["Programming"],
           "Algorithms": ["Data Structures", "Math"], "AI": ["Algorithms"]}
graph = {course: [] for course in courses}
degree = {course: len(req) for course, req in courses.items()}

for course, req in courses.items():
    for item in req:
        graph[item].append(course)

queue = deque(c for c in courses if degree[c] == 0)
order = []
while queue:
    course = queue.popleft()
    order.append(course)
    for nxt in graph[course]:
        degree[nxt] -= 1
        if degree[nxt] == 0:
            queue.append(nxt)

print("Order:", order if len(order) == len(courses) else "Cycle found")
