"""Deterministic local workflow planner for generic educational tasks."""
def plan(tasks):
    """Return task IDs in dependency order; reject missing dependencies and cycles."""
    if not isinstance(tasks, dict):
        raise ValueError("tasks must be a mapping")
    for name, deps in tasks.items():
        if not isinstance(name, str) or not name.strip() or not isinstance(deps, list) or any(not isinstance(d, str) or d not in tasks for d in deps):
            raise ValueError("invalid task or unknown dependency")
    result, active, done = [], set(), set()
    def visit(name):
        if name in active:
            raise ValueError("dependency cycle")
        if name in done:
            return
        active.add(name)
        for dep in tasks[name]:
            visit(dep)
        active.remove(name)
        done.add(name)
        result.append(name)
    for name in tasks:
        visit(name)
    return result
