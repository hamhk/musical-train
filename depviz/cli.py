"""CLI первого этапа визуализатора зависимостей."""

import sys

from .config import parse_config
from .errors import DepVizError


def print_config(config):
    for name, value in config.as_pairs():
        print(f"{name}: {value}")


def run(argv=None):
    config = parse_config(argv)
    print_config(config)
    return 0


def main(argv=None):
    try:
        return run(argv)
    except DepVizError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130
