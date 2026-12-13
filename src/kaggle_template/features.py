"""特征工程模块。每个比赛主要修改这里的逻辑。"""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from .config import Config

log = logging.getLogger(__name__)


def build_features(
    train: pd.DataFrame, test: pd.DataFrame, cfg: Config
) -> tuple[pd.DataFrame, pd.DataFrame, np.ndarray, pd.Series]:
    """构建特征。

    Returns:
        X_train, X_test, y_train, test_ids
    """
    target_col = cfg.data.target_col
    id_col = cfg.data.id_col

    y_train = train[target_col].values

    # 测试集 ID (用于提交), 不存在则按 1..N 生成 (符合 Kaggle 提交惯例)
    if id_col in test.columns:
        test_ids = test[id_col]
    else:
        test_ids = pd.Series(range(1, len(test) + 1), name=id_col)

    # 移除 id / target 列
    drop_cols = [c for c in (id_col, target_col) if c in train.columns]
    X_train = train.drop(columns=drop_cols, errors="ignore")
    X_test = test.drop(columns=[c for c in drop_cols if c in test.columns], errors="ignore")

    # ---- TODO: 在此添加自定义特征工程 ----
    # 示例: 类别特征转为 category 类型
    cat_cols = X_train.select_dtypes(exclude=[np.number]).columns.tolist()
    for col in cat_cols:
        X_train[col] = X_train[col].astype("category")
        X_test[col] = X_test[col].astype("category")

    log.info("X_train=%s, X_test=%s (类别列: %d)", X_train.shape, X_test.shape, len(cat_cols))
    return X_train, X_test, y_train, test_ids
