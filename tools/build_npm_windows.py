"""Build the Windows x64 npm release asset using Python 3.11+ and npm."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib
from urllib.request import urlopen
from zipfile import ZipFile


PYTHON_VERSION = "3.14.10"
PYTHON_ARCHIVE = f"python-{PYTHON_VERSION}-embed-amd64.zip"
PYTHON_SHA256 = "90905e64a840557d8c1bc4f5b74db3d7ee85e3ffb217611cac1c7813acea4159"
RUNTIME_REQUIREMENTS = ("prompt_toolkit==3.0.53", "Pygments==2.21.0", "wcwidth==0.9.5")

LAUNCHER = """#!/usr/bin/env node
const { spawnSync } = require('node:child_process');
const { join } = require('node:path');

const runtime = join(__dirname, 'runtime', 'python.exe');
const result = spawnSync(runtime, ['-m', 'cocehode', ...process.argv.slice(2)], {
    stdio: 'inherit',
});
if (result.error) {
    console.error(`Runtime Cocehode gagal dibuka: ${result.error.message}`);
}
process.exitCode = result.status ?? 1;
"""


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    version = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    output = root / "dist" / f"cocehode-{version}-win-x64.tgz"
    npm = shutil.which("npm.cmd") if sys.platform == "win32" else shutil.which("npm")
    if not npm:
        raise SystemExit("Perintah npm diperlukan untuk membangun paket.")
    if output.exists():
        raise SystemExit(f"Paket sudah ada: {output}")

    with TemporaryDirectory(prefix="cocehode-npm-", ignore_cleanup_errors=True) as folder:
        scratch = Path(folder)
        archive = scratch / PYTHON_ARCHIVE
        with urlopen(f"https://www.python.org/ftp/python/{PYTHON_VERSION}/{PYTHON_ARCHIVE}", timeout=30) as response:
            with archive.open("wb") as target:
                shutil.copyfileobj(response, target)
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        if digest != PYTHON_SHA256:
            raise SystemExit("Checksum runtime Python tidak cocok dengan Python.org.")

        package = scratch / "package"
        runtime = package / "runtime"
        with ZipFile(archive) as archive_file:
            archive_file.extractall(runtime)
        (runtime / "python314._pth").write_text("python314.zip\n.\nlib\n", encoding="ascii")

        lib = runtime / "lib"
        subprocess.run([
            sys.executable, "-m", "pip", "--isolated", "install", "--disable-pip-version-check",
            "--index-url", "https://pypi.org/simple", "--only-binary=:all:", "--no-compile",
            "--platform", "win_amd64", "--python-version", PYTHON_VERSION, "--implementation", "cp",
            "--target", str(lib), *RUNTIME_REQUIREMENTS,
        ], check=True)
        shutil.copytree(root / "cocehode", lib / "cocehode", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(root / "vscode-cocehode", lib / "vscode-cocehode")
        shutil.copyfile(root / "README.md", package / "README.md")
        (package / "cli.cjs").write_text(LAUNCHER, encoding="utf-8", newline="\n")
        metadata = {
            "name": "cocehode",
            "version": version,
            "description": "CLI Cocehode untuk Windows x64 dengan runtime bawaan",
            "license": "MIT",
            "bin": {"cocehode": "cli.cjs", "coce": "cli.cjs"},
            "os": ["win32"],
            "cpu": ["x64"],
            "engines": {"node": ">=16"},
            "files": ["cli.cjs", "runtime"],
        }
        (package / "package.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

        env = dict(os.environ, npm_config_cache=str(scratch / "npm-cache"))
        packed = subprocess.run(
            [npm, "pack", "--ignore-scripts", "--json", "--pack-destination", str(scratch)],
            cwd=package, env=env, check=True, capture_output=True, text=True, encoding="utf-8",
        )
        archive_path = scratch / json.loads(packed.stdout)[0]["filename"]
        output.parent.mkdir(exist_ok=True)
        with archive_path.open("rb") as source, output.open("xb") as target:
            shutil.copyfileobj(source, target)

    print(output)


if __name__ == "__main__":
    main()
