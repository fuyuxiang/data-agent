#!/usr/bin/env python3
"""Start an isolated application instance for Playwright integration tests."""
from __future__ import annotations

import os
import shutil
import signal
import subprocess
import tempfile
from pathlib import Path

from backend import create_app


def main() -> None:
    def stop(_signum, _frame):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, stop)
    with tempfile.TemporaryDirectory(prefix="meridian-browser-test-") as directory:
        run_fixture(Path(directory))


def run_fixture(storage: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("Node.js is required to build the browser fixture.")
    frontend = storage / "frontend"
    frontend.mkdir()
    # The fixture runs a repository script with a temporary output directory.
    subprocess.run(  # noqa: S603
        [str(Path(node).resolve()), str(root / "scripts" / "build.mjs"), str(frontend)],
        check=True,
        cwd=root,
    )
    # Keep the browser fixture deterministic even when the verifier uses
    # production environment settings.
    os.environ["MERIDIAN_ENV"] = "test"
    os.environ.pop("MERIDIAN_TRUSTED_HOSTS", None)
    os.environ.pop("MERIDIAN_ALLOWED_ORIGINS", None)
    os.environ["MERIDIAN_FRONTEND_DIR"] = str(frontend)
    app = create_app({
        "TESTING": True,
        "DATABASE_PATH": storage / "meridian.sqlite3",
        "STORAGE_DIR": storage,
        "SECRET_KEY": "browser-test-secret",
    })
    app.run(host="127.0.0.1", port=int(os.environ.get("MERIDIAN_BROWSER_TEST_PORT", "5013")), debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
