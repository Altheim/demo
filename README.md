# 项目简介
本仓库包含三个独立的小工具脚本：
- `log_aggregator.py`：遍历 `input/` 下的 JSON 日志，统计 `ERROR` 级别日志的各 service 计数，输出到 `output/`。
- `fetch_remote_input.py`：从远程网页抓取内嵌的 `input.json` 代码块，写入 `input/remote_input.json`。
- `connect_xshell.py`：在 Win10 上批量启动 Xshell 会话并发送预设命令。

## 环境要求
- Python 3.8+（标准库即可，`connect_xshell.py` 需额外安装 `pywin32`）
- Windows 平台（仅 `connect_xshell.py` 依赖 Win32 API）

## 目录结构
- `config/`：Xshell 任务配置文件（`xshell_tasks.json`）。
- `input/`：输入 JSON 日志或抓取的远端数据。
- `output/`：脚本输出的统计结果或抓取结果。
- `*.py`：对应的工具脚本。

## 使用方法
### 1) 抓取远程 input.json
1. 如需更改抓取地址，修改 `fetch_remote_input.py` 中的 `url`。
2. 运行：`python fetch_remote_input.py`
3. 结果写入 `input/remote_input.json`。

### 2) 统计 ERROR 日志
1. 将待分析的 JSON 放入 `input/`，格式需包含 `logs` 列表。
2. 运行：`python log_aggregator.py`
3. 统计结果写入同名文件至 `output/`，字段：
   - `error_stats`: 各 service 的 ERROR 计数（按字典序）。
   - `total_errors`: ERROR 总数。

### 3) 批量启动 Xshell 会话并发送命令
1. 安装依赖：`pip install pywin32`
2. 编辑 `config/xshell_tasks.json`：
   - `xshell_path`：Xshell 可执行文件路径。
   - `tasks`：任务列表，每项包含：
     - `name`：任务名（用于日志提示）。
     - `session_file`：Xshell 会话文件路径（*.xsh）。
     - `run_cmd`：启动后要发送的命令。
     - `title_keywords`：窗口标题匹配关键字（用于聚焦）。
     - `wait_after_launch_sec`：启动后等待时间。
     - `focus_timeout_sec`：尝试聚焦窗口的超时时间。
     - `post_cmd_delay_sec`：聚焦后发送命令的延迟。
3. 运行：`python connect_xshell.py`

## 常见问题
- `connect_xshell.py` 报缺少 `pywin32`：请先 `pip install pywin32`。
- 未找到会话或可执行文件：检查 `session_file` 与 `xshell_path` 路径配置是否正确。
- 未能自动聚焦窗口：确保窗口标题包含 `title_keywords` 中的关键字，可适当增加超时时间。 
