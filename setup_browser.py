#!/usr/bin/env python
"""
Chromium browser setup script.

Downloads the correct Chromium for the current platform and copies it
to deps/chromium/<platform>/. Supports both online and offline modes.

Usage:
    python setup_browser.py           # Auto-detect platform, download + install
    python setup_browser.py offline   # Copy from Playwright cache to deps/
    python setup_browser.py info      # Show platform info

Platforms:
    - Windows x86_64   -> deps/chromium/windows/
    - Linux ARM64       -> deps/chromium/linux-arm64/
    - Linux x86_64      -> deps/chromium/linux-x86_64/
"""

import os
import sys
import shutil
import platform
import subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


def get_platform_dir() -> str:
    system = platform.system().lower()
    machine = platform.machine().lower()
    if system == "windows":
        return "windows"
    elif system == "linux":
        if machine in ("aarch64", "arm64"):
            return "linux-arm64"
        return "linux-x86_64"
    return system


def get_playwright_cache_dir() -> str:
    system = platform.system().lower()
    if system == "windows":
        base = os.environ.get("USERPROFILE", os.path.expanduser("~"))
    else:
        base = os.environ.get("XDG_CACHE_HOME", os.path.expanduser("~/.cache"))
    return os.path.join(base, "ms-playwright")


def find_chromium_in_cache() -> str | None:
    cache = get_playwright_cache_dir()
    if not os.path.isdir(cache):
        return None
    for entry in sorted(os.listdir(cache), reverse=True):
        if entry.startswith("chromium-") and not entry.endswith("_headless_shell"):
            chrome_dir = os.path.join(cache, entry)
            for root, dirs, files in os.walk(chrome_dir):
                exe_names = ["chrome.exe", "chrome", "chromium"]
                for exe in exe_names:
                    if exe in files:
                        found = os.path.join(root, exe)
                        print(f"  Found: {found}")
                        return found
    return None


def copy_chromium_from_cache() -> bool:
    """Copy Chromium from Playwright cache to deps/chromium/<platform>/"""
    cache = get_playwright_cache_dir()
    if not os.path.isdir(cache):
        print("ERROR: Playwright cache not found. Run 'playwright install chromium' first.")
        return False

    for entry in sorted(os.listdir(cache), reverse=True):
        if entry.startswith("chromium-") and not entry.endswith("_headless_shell"):
            src_dir = os.path.join(cache, entry)
            dest_dir = os.path.join(PROJECT_ROOT, "deps", "chromium", get_platform_dir())

            if os.path.isdir(dest_dir):
                print(f"Removing existing: {dest_dir}")
                shutil.rmtree(dest_dir)

            print(f"Copying: {src_dir}")
            print(f"      -> {dest_dir}")

            for item in os.listdir(src_dir):
                if item == "__dirlock":
                    continue
                s = os.path.join(src_dir, item)
                d = os.path.join(dest_dir, item)
                if os.path.isdir(s):
                    shutil.copytree(s, d, symlinks=False, ignore_dangling_symlinks=True)
                else:
                    os.makedirs(dest_dir, exist_ok=True)
                    shutil.copy2(s, d)

            size = sum(
                os.path.getsize(os.path.join(r, f))
                for r, _, files in os.walk(dest_dir)
                for f in files
            )
            print(f"Done. Size: {size / (1024*1024):.1f} MB")
            return True

    print("ERROR: No chromium-* directory found in Playwright cache.")
    return False


def download_and_install():
    """Download Chromium via playwright, then copy to deps/"""
    print("Downloading Chromium via Playwright...")
    result = subprocess.run(
        [sys.executable, "-m", "playwright", "install", "chromium"],
        capture_output=False
    )
    if result.returncode != 0:
        print("ERROR: playwright install chromium failed.")
        print("Try running manually: python -m playwright install chromium")
        return False

    return copy_chromium_from_cache()


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "install"

    if cmd == "info":
        from src.actions.browser_config import get_platform_info, resolve_chromium_path
        info = get_platform_info()
        print(f"Platform: {info['system']} / {info['machine']}")
        print(f"Python: {info['python'].split()[0]}")
        print(f"Deps dir: {info['deps_chromium_dir']}")
        print(f"Deps exists: {info['deps_chromium_exists']}")
        path = resolve_chromium_path()
        print(f"Resolved chromium: {path or 'NOT FOUND'}")
        return

    if cmd == "offline":
        print("Copying Chromium from Playwright cache to deps/ ...")
        success = copy_chromium_from_cache()
    elif cmd == "install":
        response = input(
            "This will download ~150-400MB Chromium.\n"
            "Choose: [1] Download online  [2] Copy from Playwright cache  [3] Cancel\n"
            "> "
        )
        if response == "1":
            success = download_and_install()
        elif response == "2":
            success = copy_chromium_from_cache()
        else:
            print("Cancelled.")
            return
    else:
        print(f"Unknown command: {cmd}")
        print("Usage: python setup_browser.py [install|offline|info]")
        return

    if success:
        print("\nChromium setup complete!")
        print(f"Location: deps/chromium/{get_platform_dir()}/")
    else:
        print("\nChromium setup failed. See errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
