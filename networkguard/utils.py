
from __future__ import annotations
import platform, subprocess, socket
def is_windows() -> bool:
    return platform.system().lower().startswith("win")
def run_cmd(cmd: list[str], timeout: float = 3.0) -> tuple[int, str, str]:
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        p.kill(); out, err = p.communicate()
    return p.returncode, out, err
def reverse_dns(ip: str):
    try:
        name, _, _ = socket.gethostbyaddr(ip); return name
    except Exception:
        return None
