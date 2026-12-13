"""预测入口: 加载模型 -> 预测测试集 -> 生成提交文件。"""
from __future__ import annotations

import logging

import pandas as pd

from .config import load_config, resolve_paths
from .data import load_train_test
from .features import build_features
from .utils import load_pickle, setup_logging

log = logging.getLogger(__name__)


def main() -> None:
    setup_logging()
    cfg = load_config()
    paths = resolve_paths(cfg.paths)

    # 1. 加载数据
    train, test = load_train_test(cfg, paths)

    # 2. 特征工程 (必须与训练时保持一致)
    _, X_test, _, test_ids = build_features(train, test, cfg)

    # 3. 加载模型
    model_path = paths.models / f"{cfg.model.name}.pkl"
    model = load_pickle(model_path)
    log.info("已加载模型: %s", model_path)

    # 4. 预测并生成提交文件 (二分类取正类概率, 多分类取 argmax)
    proba = model.predict_proba(X_test)
    preds = proba[:, 1] if proba.shape[1] == 2 else proba.argmax(axis=1)

    submit_target = cfg.data.get("submit_target_col", cfg.data.target_col)
    submission = pd.DataFrame({cfg.data.id_col: test_ids, submit_target: preds})
    submission.to_csv(paths.submission / "submission.csv", index=False)
    log.info("提交文件已保存: %s", paths.submission / "submission.csv")


if __name__ == "__main__":
    main()
