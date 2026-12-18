"""Этап 4. Порядок загрузки: зависимости раньше зависящих (постпорядок DFS)."""


def load_order(graph):
    """Добавлять пакет после его зависимостей, пропуская обратные рёбра."""
    order, seen = [], set()

    def visit(node):
        seen.add(node)
        for dep in graph.edges.get(node, []):
            if dep not in seen:
                visit(dep)
        order.append(node)

    visit(graph.root)
    return order
