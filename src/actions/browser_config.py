"""
Chromium browser path resolution.

Resolves the Chromium executable path for the current platform.
Priority: config.yaml > deps/chromium/ > Playwright cache > system PATH.
"""

import os
import sys
import platform


def _get_project_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _get_deps_chromium_dir() -> str:
    root = _get_project_root()
    system = platform.system().lower()
    machine = platform.machine().lower()

    if system == "windows":
        return os.path.join(root, "deps", "chromium", "windows")
    elif system == "linux":
        if machine in ("aarch64", "arm64"):
            return os.path.join(root, "deps", "chromium", "linux-arm64")
        else:
            return os.path.join(root, "deps", "chromium", "linux-x86_64")
    else:
        return os.path.join(root, "deps", "chromium", system)


def _find_chrome_exe(dir_path: str) -> str | None:
    system = platform.system().lower()
    if system == "windows":
        candidates = ["chrome.exe"]
    elif system == "linux":
        candidates = ["chrome", "chromium", "chromium-browser"]
    else:
        candidates = ["chrome"]

    for root, dirs, files in os.walk(dir_path):
        for candidate in candidates:
            for f in files:
                if f.lower() == candidate.lower():
                    return os.path.join(root, f)
    return None


def resolve_chromium_path(explicit_path: str | None = None) -> str | None:
    """
    Resolve Chromium executable path with this priority:
    1. Explicit path from config
    2. deps/chromium/<platform>/ directory
    3. Playwright-managed cache (let Playwright handle it)
    4. Return None (Playwright will use its default)
    """
    if explicit_path and os.path.exists(explicit_path):
        return explicit_path

    deps_dir = _get_deps_chromium_dir()
    if os.path.isdir(deps_dir):
        found = _find_chrome_exe(deps_dir)
        if found:
            return found

    return None


def get_platform_info() -> dict:
    """Return platform info for diagnostics."""
    return {
        "system": platform.system(),
        "machine": platform.machine(),
        "python": sys.version,
        "deps_chromium_dir": _get_deps_chromium_dir(),
        "deps_chromium_exists": os.path.isdir(_get_deps_chromium_dir()),
    }
