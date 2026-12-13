"""下载比赛数据并复制到 data/raw。

使用 kagglehub (官方推荐), 公开比赛无需配置 API 凭据即可下载。
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import kagglehub

from kaggle_template.config import PROJECT_ROOT, load_config


def main() -> None:
    cfg = load_config()

    parser = argparse.ArgumentParser(description="下载 Kaggle 比赛数据到 data/raw。")
    parser.add_argument("-c", "--competition", default=cfg.get("competition", ""),
                        help="比赛名称 (默认取 configs/default.yaml 的 competition)")
    parser.add_argument("-o", "--output", default=None, help="输出目录 (默认 paths.raw)")
    args = parser.parse_args()

    if not args.competition:
        parser.error("请通过 -c <competition> 或 configs/default.yaml 的 competition 指定比赛名称")

    output = Path(args.output) if args.output else PROJECT_ROOT / cfg.paths.raw
    output.mkdir(parents=True, exist_ok=True)

    print(f"Downloading '{args.competition}' ...")
    download_dir = Path(kagglehub.competition_download(args.competition))

    for src in sorted(download_dir.iterdir()):
        dst = output / src.name
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(src, dst)
        print(f"  -> {dst}")

    print(f"完成: 文件已复制到 {output}\n(kagglehub 缓存目录: {download_dir})")


if __name__ == "__main__":
    main()
