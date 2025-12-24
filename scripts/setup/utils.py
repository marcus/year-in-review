"""Utility functions for the setup wizard."""

import subprocess
import sys
import os
from pathlib import Path


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).parent.parent.parent


def check_python_version() -> tuple[bool, str, str]:
    """Check Python version >= 3.9."""
    version = sys.version_info
    version_str = f"{version.major}.{version.minor}.{version.micro}"
    if version >= (3, 9):
        return True, version_str, "OK"
    return False, version_str, "Python 3.9+ required"


def check_node_version() -> tuple[bool, str | None, str]:
    """Check Node.js version >= 18."""
    try:
        result = subprocess.run(
            ["node", "--version"], capture_output=True, text=True, timeout=10
        )
        version = result.stdout.strip().lstrip("v")
        major = int(version.split(".")[0])
        if major >= 18:
            return True, version, "OK"
        return False, version, "Node.js 18+ required"
    except FileNotFoundError:
        return False, None, "Not found"
    except Exception as e:
        return False, None, str(e)


def check_npm_version() -> tuple[bool, str | None, str]:
    """Check npm is available."""
    try:
        result = subprocess.run(
            ["npm", "--version"], capture_output=True, text=True, timeout=10
        )
        version = result.stdout.strip()
        return True, version, "OK"
    except FileNotFoundError:
        return False, None, "Not found"
    except Exception as e:
        return False, None, str(e)


def check_python_deps() -> tuple[bool, str | None, str]:
    """Check if Python dependencies are installed."""
    required = ["yaml", "dotenv", "requests", "rich"]
    missing = []
    for mod in required:
        try:
            if mod == "yaml":
                __import__("yaml")
            elif mod == "dotenv":
                __import__("dotenv")
            else:
                __import__(mod)
        except ImportError:
            missing.append(mod)

    if missing:
        return False, None, f"Missing: {', '.join(missing)}"
    return True, "Installed", "OK"


def check_npm_deps() -> tuple[bool, str | None, str]:
    """Check if npm dependencies are installed."""
    node_modules = get_project_root() / "node_modules"
    if node_modules.exists() and any(node_modules.iterdir()):
        return True, "Installed", "OK"
    return False, None, "Run npm install"


def check_full_disk_access() -> tuple[bool, str]:
    """Check if we can access the iMessage database."""
    db_path = Path.home() / "Library" / "Messages" / "chat.db"
    try:
        if db_path.exists():
            with open(db_path, "rb") as f:
                f.read(1)
            return True, "OK"
        return False, "Database not found"
    except PermissionError:
        return False, "No Full Disk Access"
    except Exception as e:
        return False, str(e)


def install_python_deps() -> tuple[bool, str]:
    """Install Python dependencies."""
    req_file = get_project_root() / "scripts" / "requirements.txt"
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(req_file)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode == 0:
            return True, "Installed successfully"
        return False, result.stderr
    except Exception as e:
        return False, str(e)


def install_npm_deps() -> tuple[bool, str]:
    """Install npm dependencies."""
    try:
        result = subprocess.run(
            ["npm", "install"],
            cwd=get_project_root(),
            capture_output=True,
            text=True,
            timeout=300,
        )
        if result.returncode == 0:
            return True, "Installed successfully"
        return False, result.stderr
    except Exception as e:
        return False, str(e)


def run_script(script_name: str, timeout: int = 120) -> tuple[bool, str, str]:
    """Run a Python script from the scripts directory."""
    script_path = get_project_root() / "scripts" / script_name
    try:
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=get_project_root(),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", f"Script timed out after {timeout}s"
    except Exception as e:
        return False, "", str(e)


def start_dev_server() -> subprocess.Popen | None:
    """Start the npm dev server in the background."""
    try:
        process = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=get_project_root(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        return process
    except Exception:
        return None


def open_browser(url: str = "http://localhost:5173") -> bool:
    """Open the browser to the given URL."""
    import webbrowser
    try:
        webbrowser.open(url)
        return True
    except Exception:
        return False


def apple_timestamp_to_datetime(timestamp: int):
    """Convert Apple timestamp to datetime."""
    from datetime import datetime, timedelta

    apple_epoch = datetime(2001, 1, 1)
    if timestamp > 1e15:
        seconds = timestamp / 1e9
    elif timestamp > 1e12:
        seconds = timestamp / 1e6
    else:
        seconds = timestamp
    return apple_epoch + timedelta(seconds=seconds)
