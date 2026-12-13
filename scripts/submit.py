"""提交预测结果到 Kaggle。"""
from __future__ import annotations

import argparse
from pathlib import Path

from kaggle.api.kaggle_api_extended import KaggleApi

from kaggle_template.config import PROJECT_ROOT, load_config


def main() -> None:
    cfg = load_config()

    parser = argparse.ArgumentParser(description="提交预测结果到 Kaggle。")
    parser.add_argument("-c", "--competition", default=cfg.get("competition", ""))
    parser.add_argument("-f", "--file", default=None, help="提交 CSV 路径 (默认 submission/submission.csv)")
    parser.add_argument("-m", "--message", default="submission", help="提交说明")
    args = parser.parse_args()

    if not args.competition:
        parser.error("请通过 -c <competition> 或 configs/default.yaml 的 competition 指定比赛名称")

    submission = Path(args.file) if args.file else PROJECT_ROOT / cfg.paths.submission / "submission.csv"
    if not submission.exists():
        raise FileNotFoundError(f"提交文件不存在: {submission}")

    api = KaggleApi()
    api.authenticate()
    print(f"Submitting {submission} -> '{args.competition}' ({args.message}) ...")
    api.competition_submit(str(submission), args.message, args.competition)


if __name__ == "__main__":
    main()
