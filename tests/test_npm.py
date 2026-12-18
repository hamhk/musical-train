from contextlib import redirect_stdout
from http import HTTPStatus
from io import BytesIO, StringIO
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

from depviz.cli import main
from depviz.errors import RepositoryError
from depviz.npm import NpmRepository


REGISTRY = "https://registry.npmjs.org"
DATA = {
    "dist-tags": {"latest": "1.2.0"},
    "versions": {
        "1.0.0": {"dependencies": {"alpha": "^1.0.0"}},
        "1.2.0": {"dependencies": {"beta": "^2.0.0"}, "devDependencies": {
            "helper": "1.0.0"
        }},
    },
}


def packument():
    return BytesIO(json.dumps(DATA).encode("utf-8"))


class NpmTests(unittest.TestCase):
    def test_read_from_registry_and_encode_scope(self):
        with patch("urllib.request.urlopen", return_value=packument()) as req:
            repo = NpmRepository(REGISTRY, "@scope/demo", "^1.0.0")
            self.assertEqual(repo.direct_dependencies("@scope/demo"), ["beta"])
            self.assertEqual(repo.label("@scope/demo"), "@scope/demo@1.2.0")
            self.assertEqual(req.call_args.args[0].full_url,
                             f"{REGISTRY}/@scope%2Fdemo")

    def test_version_not_found(self):
        with patch("urllib.request.urlopen", return_value=packument()):
            repo = NpmRepository(REGISTRY, "demo", "9.0.0")
            with self.assertRaisesRegex(RepositoryError, "9.0.0"):
                repo.direct_dependencies("demo")

    def test_missing_package(self):
        error = HTTPError(
            REGISTRY, HTTPStatus.NOT_FOUND, "Not Found", None, None
        )
        with patch("urllib.request.urlopen", side_effect=error):
            repo = NpmRepository(REGISTRY, "missing")
            with self.assertRaisesRegex(RepositoryError, "missing"):
                repo.direct_dependencies("missing")

    def test_cli_prints_only_direct_dependencies(self):
        stdout = StringIO()
        with patch("urllib.request.urlopen", return_value=packument()):
            with redirect_stdout(stdout):
                self.assertEqual(main(["-p", "demo", "--direct"]), 0)
        self.assertEqual(stdout.getvalue().splitlines(), [
            "Прямые зависимости demo@1.2.0:", "  beta",
        ])
