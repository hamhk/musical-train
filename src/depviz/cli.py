import os
import sys

from .config import parse_config
from .errors import DepVizError, RepositoryError


def _make_repo(cfg):
    if cfg.test_mode:
        from .testrepo import TestRepository
        repo = TestRepository(cfg.repo)
        if not repo.has(cfg.package):
            raise RepositoryError(
                f"пакет {cfg.package} не описан в файле {cfg.repo}"
            )
        return repo
    from .npm import NpmRepository
    return NpmRepository(cfg.repo, cfg.package, cfg.package_version)


def _print_direct(repo, package):
    """Показать зависимости пакета без обхода графа."""
    deps = repo.direct_dependencies(package)
    print(f"Прямые зависимости {repo.label(package)}:")
    for dep in deps:
        print(f"  {dep}")
    if not deps:
        print("  (нет)")


def _print_graph(graph, cfg):
    """Вывести статистику, циклы и запрошенные представления графа."""
    print(f"Узлов в графе: {len(graph.labels)}, "
          f"рёбер: {sum(len(v) for v in graph.edges.values())}")
    for cyc in graph.cycles:
        print("Обнаружен цикл: " + " -> ".join(cyc))

    if cfg.load_order:
        from .loadorder import load_order
        print("\nПорядок загрузки:")
        for i, n in enumerate(load_order(graph), 1):
            print(f"  {i}. {graph.labels[n]}")

    if cfg.ascii_tree:
        from .asciitree import render_tree
        print("\n" + render_tree(graph))


def _save_graph(graph, cfg):
    """Сохранить описание Mermaid и при необходимости изображение."""
    from .mermaid import to_mermaid
    text = to_mermaid(graph)
    mmd_path = os.path.splitext(cfg.output)[0] + ".mmd"
    with open(mmd_path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"\nMermaid-описание сохранено: {mmd_path}")

    if not cfg.no_image:
        from .render import render_png
        render_png(text, cfg.output)
        print(f"Изображение графа сохранено: {cfg.output}")


def run(argv=None):
    """Выбрать режим до обращения к репозиторию и построения графа."""
    cfg = parse_config(argv)
    if cfg.show_config:
        for key, value in cfg.as_pairs():
            print(f"{key}: {value}")
        print()
        if not (cfg.direct or cfg.load_order or cfg.ascii_tree):
            return 0

    repo = _make_repo(cfg)
    if cfg.direct:
        _print_direct(repo, cfg.package)
        return 0

    from .graph import build_graph
    graph = build_graph(cfg.package, repo)
    _print_graph(graph, cfg)
    _save_graph(graph, cfg)
    return 0


def main(argv=None):
    try:
        return run(argv)
    except (DepVizError, OSError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130
