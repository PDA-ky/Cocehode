"""Check the latest stable Cocehode version published to npm."""

import json
import re
import sys
from threading import Event, Thread
from typing import Optional, Tuple
from urllib.request import urlopen

from cocehode import __version__


REGISTRY_LATEST = "https://registry.npmjs.org/cocehode/latest"


def version_parts(version: str) -> Tuple[int, int, int]:
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Versi dari npm tidak valid.")
    major, minor, patch = version.split(".")
    return int(major), int(minor), int(patch)


def available_update() -> Optional[str]:
    with urlopen(REGISTRY_LATEST, timeout=4) as response:
        package = json.load(response)
    if not isinstance(package, dict) or package.get("name") != "cocehode":
        raise ValueError("Metadata paket Cocehode tidak valid.")
    version = package.get("version")
    if version_parts(version) > version_parts(__version__):
        return version
    return None


def check_for_update(quiet: bool = False) -> int:
    try:
        latest = available_update()
    except (OSError, ValueError):
        print("Gagal memeriksa versi Cocehode. Coba lagi saat npm dapat diakses.", file=sys.stderr)
        return 1

    if quiet:
        if latest:
            print(latest)
    elif latest:
        print(f"Cocehode {latest} tersedia. Jalankan 'cocehode upgrade' untuk memasangnya.")
    else:
        print(f"Cocehode {__version__} sudah terbaru.")
    return 0


def start_update_notice() -> Event:
    """Check once without delaying startup of the interactive prompt."""
    stopped = Event()

    def notify():
        try:
            latest = available_update()
        except (OSError, ValueError):
            return
        if latest and not stopped.is_set():
            print(
                f"Pembaruan Cocehode {latest} tersedia. Keluar dari REPL, lalu jalankan 'cocehode upgrade'.",
                flush=True,
            )

    Thread(target=notify, daemon=True).start()
    return stopped
