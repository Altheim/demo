"""从远程网页提取内嵌的 input.json 并保存到 input/remote_input.json。"""

import re
import sys
import urllib.request
from pathlib import Path


def fetch_html(url: str) -> str:
    with urllib.request.urlopen(url) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def extract_json(html: str) -> str:
    pattern = r'"value":"(\{[\s\S]*?\})","language":"json"'
    match = re.search(pattern, html)
    if not match:
        raise SystemExit("未找到内嵌的 input.json 代码块")
    json_block = match.group(1)
    json_block = json_block.replace("\\n", "\n")
    json_block = json_block.replace("\\t", "    ")
    json_block = json_block.replace('\\"', '"')
    return json_block.strip()


def main() -> None:
    url = "http://192.168.8.67:8888/"
    html = fetch_html(url)
    json_block = extract_json(html)

    output_path = Path("input") / "remote_input.json"
    output_path.write_text(json_block, encoding="utf-8")


if __name__ == "__main__":
    main()
