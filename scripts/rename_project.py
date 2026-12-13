"""一键重命名项目 (包名 / 项目名 / 所有代码引用)。

用法:
    python scripts/rename_project.py <new_name>

示例:
    python scripts/rename_project.py my-competition
    python scripts/rename_project.py digit_recognizer
    python scripts/rename_project.py MyCompetition

说明:
    根据 <new_name> 自动推导:
      - 包名 (snake_case): my_competition
      - 项目名 (kebab-case): my-competition
    并完成: 重命名 src/kaggle_template 目录 + 替换 pyproject.toml / Makefile /
    scripts / tests 中的所有引用。
    顶层目录名与 README 不在自动替换范围内 (README 含仓库 URL, 需手动确认)。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

OLD_PACKAGE = "kaggle_template"
OLD_PROJECT = "kaggle-template"

# 需要做文本替换的文件 (相对项目根目录)
TEXT_FILES = [
    "pyproject.toml",
    "Makefile",
    "scripts/download_data.py",
    "scripts/submit.py",
    "tests/test_config.py",
]


def to_snake(name: str) -> str:
    """任意命名风格 -> snake_case。"""
    name = name.strip().strip("/")
    name = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)  # camelCase -> snake_case
    name = re.sub(r"[^a-zA-Z0-9]+", "_", name)            # 其他分隔符 -> 下划线
    return name.strip("_").lower()


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("用法: python scripts/rename_project.py <new_name>")

    new_package = to_snake(sys.argv[1])
    new_project = new_package.replace("_", "-")

    if not new_package:
        sys.exit("项目名称不能为空")
    if new_package == OLD_PACKAGE:
        print("名称未变化, 无需重命名。")
        return

    old_pkg_dir = PROJECT_ROOT / "src" / OLD_PACKAGE
    new_pkg_dir = PROJECT_ROOT / "src" / new_package

    if not old_pkg_dir.exists():
        sys.exit(f"未找到包目录 {old_pkg_dir}, 可能已经重命名过。")
    if new_pkg_dir.exists():
        sys.exit(f"目标目录已存在: {new_pkg_dir}")

    # 1. 重命名包目录
    old_pkg_dir.rename(new_pkg_dir)
    print(f"[1/2] 包目录: src/{OLD_PACKAGE} -> src/{new_package}")

    # 2. 替换文本引用
    for rel in TEXT_FILES:
        path = PROJECT_ROOT / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        new_text = text.replace(OLD_PACKAGE, new_package).replace(OLD_PROJECT, new_project)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8")
            print(f"[2/2] 已更新: {rel}")

    print()
    print(f"完成! 项目已重命名: 包名={new_package}, 项目名={new_project}")
    print("提示:")
    print("  - 顶层目录名请手动重命名 (脚本无法在运行中重命名自身所在目录)")
    print("  - README 中的仓库 URL 等未自动替换, 请按需手动修改")


if __name__ == "__main__":
    main()
