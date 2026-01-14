"""遍历 input 目录下所有 JSON，过滤 ERROR，统计各 service 次数并输出到 output 目录对应文件。"""

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List


def load_input_file(path: Path) -> Dict[str, Any]:
    """读取并解析输入文件的 JSON 内容。"""
    if not path.is_file():
        raise FileNotFoundError(f"未找到输入文件：{path}")
    data = path.read_text(encoding="utf-8")
    if not data.strip():
        return {}
    return json.loads(data)


def aggregate_errors(logs: List[Dict[str, Any]]) -> Dict[str, int]:
    """过滤 level 为 ERROR 的日志并按 service 计数（忽略大小写，去除空白）。"""
    counter: Counter[str] = Counter()
    for item in logs:
        try:
            level = item.get("level")
            if isinstance(level, str) and level.strip().upper() == "ERROR":
                service = item.get("service")
                if isinstance(service, str):
                    counter[service] += 1
        except Exception:
            # 若单条日志格式异常则跳过
            continue
    return dict(counter)


def main() -> None:
    base_dir = Path(__file__).parent
    input_dir = base_dir / "input"
    output_dir = base_dir / "output"

    input_files = sorted(p for p in input_dir.glob("*.json") if p.is_file())
    if not input_files:
        raise SystemExit(f"未在输入目录找到 JSON 文件：{input_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)

    for input_path in input_files:
        payload = load_input_file(input_path)
        logs = payload.get("logs") if isinstance(payload, dict) else None
        if not isinstance(logs, list):
            logs = []

        stats = aggregate_errors(logs)
        total_errors = sum(stats.values())
        # 字典序输出
        sorted_stats = {k: stats[k] for k in sorted(stats.keys())}
        result = {"error_stats": sorted_stats, "total_errors": total_errors}

        output_path = output_dir / input_path.name
        with output_path.open("w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
