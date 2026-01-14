"""
在 Win10 上批量启动 Xshell 8 任务：
1) 通过配置文件定义多个会话及启动后要执行的命令；
2) 自动聚焦窗口并发送命令。

使用方式：
1. 安装依赖： pip install pywin32
2. 编辑 config/xshell_tasks.json，配置 xshell_path 与 tasks 列表
3. 运行： python connect_xshell.py
"""

import json
import os
import time
import subprocess
from pathlib import Path
from typing import Any, Dict, List

import win32con
import win32gui


def load_config(path: Path) -> Dict[str, Any]:
    """加载配置文件，不存在则报错。"""
    if not path.is_file():
        raise FileNotFoundError(f"未找到配置文件：{path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def run_task(task: Dict[str, Any], xshell_path: Path) -> None:
    """执行单个任务：启动会话、聚焦、发送命令。"""
    try:
        import win32com.client  # 依赖 pywin32
    except ImportError as exc:
        raise SystemExit("请先安装 pywin32： pip install pywin32") from exc

    session_file = Path(task["session_file"])
    run_cmd = task["run_cmd"]
    wait_after_launch = float(task.get("wait_after_launch_sec", 3))
    focus_timeout = float(task.get("focus_timeout_sec", 10))
    post_cmd_delay = float(task.get("post_cmd_delay_sec", 0.3))
    title_keywords = [k.lower() for k in task.get("title_keywords", [])]
    if not title_keywords:
        title_keywords = ["xshell"]

    if not session_file.is_file():
        raise FileNotFoundError(f"未找到会话文件：{session_file}")
    if not xshell_path.is_file():
        raise FileNotFoundError(f"未找到 Xshell：{xshell_path}")

    subprocess.Popen([str(xshell_path), str(session_file)])
    time.sleep(wait_after_launch)

    shell = win32com.client.Dispatch("WScript.Shell")

    def _match_titles() -> List[str]:
        """枚举窗口标题，返回包含关键字的列表（忽略大小写）。"""
        matched: List[str] = []

        def _enum_handler(hwnd: int, _ctx) -> None:
            if not win32gui.IsWindowVisible(hwnd):
                return
            title = win32gui.GetWindowText(hwnd)
            if not title:
                return
            lowered = title.lower()
            if any(key in lowered for key in title_keywords):
                matched.append(title)

        win32gui.EnumWindows(_enum_handler, None)
        return matched

    def _activate_window(title: str) -> bool:
        """尝试聚焦窗口，失败返回 False。"""
        try:
            if shell.AppActivate(title):
                return True
        except Exception:
            pass

        hwnd = win32gui.FindWindow(None, title)
        if hwnd:
            try:
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(hwnd)
                return True
            except Exception:
                return False
        return False

    def focus_xshell(timeout: float) -> bool:
        """在给定时间内反复尝试聚焦 Xshell 窗口。"""
        deadline = time.time() + timeout
        while time.time() < deadline:
            for t in _match_titles():
                if _activate_window(t):
                    return True
            time.sleep(0.5)
        return False

    if not focus_xshell(focus_timeout):
        print(f"[任务 {task.get('name', '')}] 未能自动聚焦 Xshell 窗口，请手动切换后再执行命令。")
        return

    time.sleep(post_cmd_delay)
    shell.SendKeys(run_cmd + "{ENTER}")


def main() -> None:
    config_path = Path(__file__).parent / "config" / "xshell_tasks.json"
    config = load_config(config_path)

    xshell_path = Path(config.get("xshell_path", r"E:\softsware\xshell\Xshell.exe"))
    tasks = config.get("tasks", [])
    if not tasks:
        raise SystemExit("配置文件中未找到 tasks 列表。")

    for task in tasks:
        run_task(task, xshell_path)


if __name__ == "__main__":
    main()
