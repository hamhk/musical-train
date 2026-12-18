from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import unittest

from depviz.cli import main
from depviz.config import parse_config
from depviz.errors import ConfigError


EXAMPLE = Path(__file__).resolve().parents[1] / "examples/sample.txt"


class ConfigTests(unittest.TestCase):
    def test_registry_flags(self):
        config = parse_config([
            "-p", "@scope/package", "-r", "https://example.org/",
            "-o", "result.png", "--package-version", "1.2.3", "-a",
        ])
        self.assertEqual(config.repo, "https://example.org")
        self.assertEqual(config.output, "result.png")
        self.assertEqual(config.package_version, "1.2.3")
        self.assertTrue(config.ascii_tree)

    def test_test_repository_file(self):
        config = parse_config(["-p", "A", "-t", "-r", str(EXAMPLE)])
        self.assertTrue(config.test_mode)
        self.assertEqual(config.repo, str(EXAMPLE))

    def test_invalid_options(self):
        cases = (
            [], ["-p", "Bad Name"], ["-p", "express", "-r", "ftp://host"],
            ["-p", "express", "-r", "http://["],
            ["-p", "express", "-o", "result.jpg"], ["-p", "A", "-t"],
            ["-p", "a", "-t", "-r", str(EXAMPLE)],
            ["-p", "A", "-t", "-r", str(EXAMPLE) + ".missing"],
            ["-p", "express", "--package-version", ""],
        )
        for args in cases:
            with self.subTest(args=args), self.assertRaises(ConfigError):
                parse_config(args)

    def test_cli_prints_values(self):
        stdout = StringIO()
        with redirect_stdout(stdout):
            self.assertEqual(main(["-p", "express", "--show-config"]), 0)
        self.assertIn("package: express", stdout.getvalue())
        self.assertIn("output: graph.png", stdout.getvalue())

    def test_cli_reports_bad_output(self):
        stderr = StringIO()
        with redirect_stderr(stderr):
            self.assertEqual(main(["-p", "express", "-o", "bad.jpg"]), 2)
        self.assertIn(".png", stderr.getvalue())
