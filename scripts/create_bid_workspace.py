#!/usr/bin/env python
"""Create a standard bid task workspace.

This script belongs to the bid-delivery-skill-pack and is intentionally
portable. By default it creates the workspace under the current directory;
use --root to target a project-specific output folder.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path


DEFAULT_ROOT = Path.cwd()
WORKSPACE_DIRS = [
    ("00_source", "招标文件、评分办法、用户材料和其他源材料"),
    ("01_analysis", "需求拆解、评分点识别、风险项和内部分析"),
    ("02_drafts", "MD 正文草稿、表格草稿和写入 DOCX 前的响应内容"),
    ("03_html_demo", "HTML demo、截图、浏览器核验材料和页面资产"),
    ("04_docx", "由 MD 转出的 DOCX/Word 文档、中间版、交付版和格式核验材料"),
    ("05_review", "审查意见、闭环记录、验证报告和待确认项"),
]
INVALID_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def sanitize_name(name: str) -> str:
    cleaned = INVALID_CHARS.sub("_", name).strip().strip(".")
    cleaned = re.sub(r"\s+", " ", cleaned)
    if not cleaned:
        raise ValueError("workspace name cannot be empty after sanitization")
    if cleaned.upper() in RESERVED_NAMES:
        cleaned = f"{cleaned}_workspace"
    return cleaned


def build_index(task_name: str, workspace: Path) -> str:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dir_rows = "\n".join(
        f"| `{name}/` | {purpose} | 待补充 |" for name, purpose in WORKSPACE_DIRS
    )
    workspace_display = workspace.as_posix()
    return f"""# {task_name} 投标任务工作区索引

## 基本信息

| 项目 | 内容 |
|---|---|
| 任务名称 | {task_name} |
| 工作区路径 | `{workspace_display}` |
| 创建时间 | {created_at} |
| 当前状态 | 初始化 |
| 下一步动作 | 补充源材料、确认交付物类型和读者边界 |

## 目录索引

| 目录 | 用途 | 当前状态 |
|---|---|---|
{dir_rows}

## 源材料

| 材料名称 | 路径 | 来源优先级 | 备注 |
|---|---|---|---|
| 待补充 | `00_source/` | 待确认 | 不得伪造未确认材料 |

## 目标输出

| 交付物 | 路径 | 读者边界 | 当前状态 |
|---|---|---|---|
| MD 正文草稿 | `02_drafts/` | 待确认 | 待补充 |
| DOCX/Word 正式文档 | `04_docx/` | 待确认 | 待补充 |

## MD 转 DOCX/Word 记录

| 项目 | 内容 |
|---|---|
| MD 源文件 | 待确认 |
| DOCX/Word 输出文件 | 待确认 |
| 转换命令或脚本 | 待确认 |
| 模板文件 | 待确认 |
| 样式核验 | 待确认 |
| 题注/图片/表格核验 | 待确认 |

## 待确认事项

- 待读取招标文件、评分办法、模板和用户补充材料后确认。

## 验证记录

| 时间 | 命令或检查 | 结果 | 备注 |
|---|---|---|---|
| {created_at} | 创建标准任务工作区 | 已完成 | 由 `bid-delivery-skill-pack/scripts/create_bid_workspace.py` 生成 |

## 变更记录

| 时间 | 文件或目录 | 动作 | 说明 |
|---|---|---|---|
| {created_at} | `{workspace_display}` | 初始化 | 创建标准目录结构 |
"""


def create_workspace(args: argparse.Namespace) -> dict[str, object]:
    task_name = args.name.strip()
    if not task_name:
        raise ValueError("--name cannot be empty")

    root = Path(args.root).expanduser().resolve()
    workspace_name = sanitize_name(args.dir_name or task_name)
    workspace = (root / workspace_name).resolve()

    if args.dry_run:
        return {
            "workspace": str(workspace),
            "created_dirs": [name for name, _ in WORKSPACE_DIRS],
            "index": "would_create" if not (workspace / "index.md").exists() else "exists",
            "dry_run": True,
        }

    workspace.mkdir(parents=True, exist_ok=True)

    created_dirs: list[str] = []
    existing_dirs: list[str] = []
    for directory, _purpose in WORKSPACE_DIRS:
        path = workspace / directory
        if path.exists():
            existing_dirs.append(directory)
        else:
            path.mkdir(parents=True)
            created_dirs.append(directory)

    index_path = workspace / "index.md"
    index_existed = index_path.exists()
    index_status = "exists"
    if args.force_index or not index_existed:
        index_path.write_text(build_index(task_name, workspace), encoding="utf-8")
        index_status = "overwritten" if index_existed else "created"

    return {
        "workspace": str(workspace),
        "created_dirs": created_dirs,
        "existing_dirs": existing_dirs,
        "index": index_status,
        "index_path": str(index_path),
        "dry_run": False,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a standard bid task workspace structure."
    )
    parser.add_argument("--name", required=True, help="Bid task name shown in index.md")
    parser.add_argument(
        "--root",
        default=str(DEFAULT_ROOT),
        help="Root directory for task workspaces. Defaults to the current directory.",
    )
    parser.add_argument(
        "--dir-name",
        help="Optional directory name. Defaults to sanitized --name.",
    )
    parser.add_argument(
        "--force-index",
        action="store_true",
        help="Overwrite index.md if it already exists.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show the workspace path and planned directories without writing files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON output.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    result = create_workspace(args)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Workspace: {result['workspace']}")
        print(f"Index: {result['index']}")
        created_dirs = result.get("created_dirs") or []
        existing_dirs = result.get("existing_dirs") or []
        if created_dirs:
            print("Created directories: " + ", ".join(created_dirs))
        if existing_dirs:
            print("Existing directories: " + ", ".join(existing_dirs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
