"""Параметры командной строки и их проверка."""

import argparse
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from .errors import ConfigError


DEFAULT_REGISTRY = "https://registry.npmjs.org"
NPM_NAME = re.compile(
    r"(?:@[a-z0-9][a-z0-9._~-]*/)?[a-z0-9][a-z0-9._~-]*"
)
TEST_NAME = re.compile(r"[A-Z]+")


@dataclass
class Config:
    package: str
    repo: str
    test_mode: bool
    output: str
    ascii_tree: bool
    package_version: Optional[str]
    show_config: bool
    direct: bool
    load_order: bool
    no_image: bool

    def as_pairs(self):
        return [
            ("package", self.package),
            ("package_version", self.package_version or "latest"),
            ("repo", self.repo),
            ("test_mode", self.test_mode),
            ("output", self.output),
            ("ascii_tree", self.ascii_tree),
        ]


class ConfigParser(argparse.ArgumentParser):
    """Передаёт ошибки аргументов в общий обработчик командной строки."""

    def error(self, message):
        raise ConfigError(message)


def build_parser() -> argparse.ArgumentParser:
    parser = ConfigParser(
        prog="depviz",
        description="Граф зависимостей npm-пакета.",
    )
    parser.add_argument(
        "-p", "--package", required=True, help="анализируемый пакет"
    )
    parser.add_argument("--package-version", help="версия или диапазон npm")
    parser.add_argument("-r", "--repo", help="URL реестра или тестовый файл")
    parser.add_argument(
        "-t", "--test-mode", action="store_true", help="тестовый репозиторий"
    )
    parser.add_argument(
        "-o", "--output", default="graph.png", help="путь к PNG-файлу"
    )
    parser.add_argument(
        "-a", "--ascii-tree", action="store_true", help="показать ASCII-дерево"
    )
    parser.add_argument(
        "--show-config", action="store_true", help="показать параметры"
    )
    parser.add_argument(
        "--direct", action="store_true", help="показать прямые зависимости"
    )
    parser.add_argument(
        "--load-order", action="store_true", help="показать порядок загрузки"
    )
    parser.add_argument(
        "--no-image", action="store_true", help="сохранить только .mmd"
    )
    return parser


def test_repo_path(package, repo, version):
    if not TEST_NAME.fullmatch(package):
        raise ConfigError("тестовый пакет обозначается буквами A–Z")
    if repo is None:
        raise ConfigError("для тестового режима укажите --repo")
    if not Path(repo).is_file():
        raise ConfigError(f"не найден файл тестового репозитория: {repo}")
    if version is not None:
        raise ConfigError("--package-version доступна только для npm")
    return repo


def registry_url(package, repo):
    if not NPM_NAME.fullmatch(package):
        raise ConfigError(f"некорректное имя npm-пакета: {package!r}")
    address = DEFAULT_REGISTRY if repo is None else repo
    try:
        parsed = urlparse(address)
        host = parsed.hostname
        parsed.port
    except ValueError as error:
        raise ConfigError(f"некорректный URL реестра: {address!r}") from error
    if parsed.scheme not in ("http", "https") or not host:
        raise ConfigError(f"ожидается URL http:// или https://: {address!r}")
    if parsed.query or parsed.fragment:
        raise ConfigError("URL реестра должен быть без запроса и фрагмента")
    return address.rstrip("/")


def output_path(value):
    output = Path(value)
    if output.suffix.lower() != ".png":
        raise ConfigError("имя файла изображения должно оканчиваться на .png")
    if output.is_dir() or not output.parent.is_dir():
        raise ConfigError(f"некорректный путь к выходному файлу: {value}")
    return value


def parse_config(argv=None) -> Config:
    args = build_parser().parse_args(argv)
    name = args.package.strip()
    version = args.package_version
    if version is not None and not version.strip():
        raise ConfigError("--package-version не может быть пустым")
    if args.test_mode:
        repo = test_repo_path(name, args.repo, version)
    else:
        repo = registry_url(name, args.repo)
    return Config(
        package=name, package_version=version, repo=repo,
        test_mode=args.test_mode, output=output_path(args.output),
        ascii_tree=args.ascii_tree, show_config=args.show_config,
        direct=args.direct, load_order=args.load_order, no_image=args.no_image,
    )
