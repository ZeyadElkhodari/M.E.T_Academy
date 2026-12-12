graph = {"A": ["B"], "B": ["C"], "C": ["A"], "D": ["A"]}
state = {}

def visit(node):
    state[node] = 1
    for nxt in graph[node]:
        if state.get(nxt) == 1 or (state.get(nxt, 0) == 0 and visit(nxt)):
            return True
    state[node] = 2
    return False

cycle = any(state.get(node, 0) == 0 and visit(node) for node in graph)
print("Cycle:", "Found" if cycle else "Not found")
