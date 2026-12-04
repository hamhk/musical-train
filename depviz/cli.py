"""CLI для просмотра прямых зависимостей npm."""

import sys

from .config import parse_config
from .errors import ConfigError, DepVizError
from .npm import NpmRepository


def print_config(config):
    for name, value in config.as_pairs():
        print(f"{name}: {value}")


def run(argv=None):
    config = parse_config(argv)
    if config.show_config:
        print_config(config)
        if not config.direct:
            return 0
    if config.test_mode:
        raise ConfigError("на этом этапе сбор зависимостей доступен для npm")
    repo = NpmRepository(config.repo, config.package, config.package_version)
    dependencies = repo.direct_dependencies(config.package)
    print(f"Прямые зависимости {repo.label(config.package)}:")
    for name in dependencies:
        print(f"  {name}")
    if not dependencies:
        print("  (нет)")
    return 0


def main(argv=None):
    try:
        return run(argv)
    except DepVizError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130
