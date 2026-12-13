"""训练入口: 交叉验证 -> 全量训练 -> 保存模型与 OOF 预测。

自动适配二分类 (roc_auc) 与多分类 (accuracy)。
"""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold

from .config import load_config, resolve_paths
from .data import load_train_test
from .features import build_features
from .models import get_model
from .utils import save_pickle, seed_everything, setup_logging

log = logging.getLogger(__name__)


def _score(y_true: np.ndarray, proba: np.ndarray, n_classes: int) -> float:
    """根据类别数选择评估指标: 二分类用 AUC, 多分类用准确率。"""
    if n_classes == 2:
        return float(roc_auc_score(y_true, proba[:, 1]))
    return float(accuracy_score(y_true, proba.argmax(axis=1)))


def main() -> None:
    setup_logging()
    cfg = load_config()
    paths = resolve_paths(cfg.paths)
    seed_everything(cfg.random_seed)

    # 1. 加载数据
    train, test = load_train_test(cfg, paths)

    # 2. 特征工程
    X_train, X_test, y_train, _ = build_features(train, test, cfg)

    n_classes = len(np.unique(y_train))
    metric = "roc_auc" if n_classes == 2 else "accuracy"
    log.info("类别数: %d, 评估指标: %s", n_classes, metric)

    # 3. 交叉验证
    n_folds = cfg.training.n_folds
    skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=cfg.random_seed)
    oof_proba = np.zeros((len(X_train), n_classes))

    for fold, (trn_idx, val_idx) in enumerate(skf.split(X_train, y_train)):
        model = get_model(cfg)
        model.fit(X_train.iloc[trn_idx], y_train[trn_idx])
        oof_proba[val_idx] = model.predict_proba(X_train.iloc[val_idx])
        log.info("Fold %d: %s = %.5f", fold, metric, _score(y_train[val_idx], oof_proba[val_idx], n_classes))

    log.info("CV %s = %.5f", metric, _score(y_train, oof_proba, n_classes))

    # 4. 全量训练
    model = get_model(cfg)
    model.fit(X_train, y_train)

    # 5. 保存模型与 OOF 预测概率
    paths.models.mkdir(parents=True, exist_ok=True)
    save_pickle(model, paths.models / f"{cfg.model.name}.pkl")
    pd.DataFrame(oof_proba, index=X_train.index).to_csv(paths.models / "oof_proba.csv", index=False)
    log.info("模型已保存到 %s", paths.models)


if __name__ == "__main__":
    main()
