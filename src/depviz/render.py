"""Рендер Mermaid -> PNG: локальный mmdc (если есть) либо сервис mermaid.ink."""
import base64
import json
import os
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

from .errors import DepVizError

PNG_SIG = b"\x89PNG\r\n\x1a\n"


def _mmdc_command():
    local = Path(__file__).resolve().parents[2] / "node_modules"
    cli = local / "@mermaid-js" / "mermaid-cli" / "src" / "cli.js"
    node = shutil.which("node")
    if node and cli.is_file():
        return [node, str(cli)]
    exe = shutil.which("mmdc")
    return [exe] if exe else []


def _chrome_path():
    configured = os.environ.get("PUPPETEER_EXECUTABLE_PATH")
    if configured:
        return configured
    for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        directory = os.environ.get(key)
        if directory:
            chrome = Path(directory) / "Google/Chrome/Application/chrome.exe"
            if chrome.is_file():
                return str(chrome)
    return None


def _via_mmdc(text, path):
    command = _mmdc_command()
    if not command:
        return False
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "graph.mmd").write_text(text, encoding="utf-8")
        options = ["-i", "graph.mmd", "-o", "graph.png", "-b", "white"]
        chrome = _chrome_path()
        if chrome:
            settings = json.dumps({"executablePath": chrome})
            (work / "browser.json").write_text(settings, encoding="utf-8")
            options.extend(["-p", "browser.json"])
        try:
            result = subprocess.run(
                [*command, *options], cwd=work,
                capture_output=True, encoding="utf-8",
                errors="replace", timeout=60,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise DepVizError(
                f"не удалось запустить Mermaid CLI: {error}"
            ) from error
        png = work / "graph.png"
        if result.returncode or not png.is_file():
            detail = result.stderr.strip() or result.stdout.strip()
            raise DepVizError(f"Mermaid CLI не создал PNG: {detail}")
        shutil.copyfile(png, path)
    return True


def _via_mermaid_ink(text, path, timeout=30):
    b64 = base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii")
    url = f"https://mermaid.ink/img/{b64}?type=png&bgColor=white"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            data = r.read()
    except (urllib.error.URLError, TimeoutError) as e:
        raise DepVizError(
            f"не удалось получить PNG от mermaid.ink: {e}. "
            "Для локального рендера установите Mermaid CLI по README."
        ) from e
    if not data.startswith(PNG_SIG):
        raise DepVizError(
            "mermaid.ink вернул не PNG (возможно, граф слишком большой)"
        )
    with open(path, "wb") as f:
        f.write(data)


def render_png(text, path):
    if _via_mmdc(text, path):
        return
    _via_mermaid_ink(text, path)
