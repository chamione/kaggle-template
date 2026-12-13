"""模型工厂: 根据配置创建模型。"""
from __future__ import annotations

import logging

from .config import Config

log = logging.getLogger(__name__)


def get_model(cfg: Config):
    """根据 ``cfg.model.name`` 创建模型实例。"""
    name = cfg.model.name.lower()
    params = dict(cfg.model.params or {})

    if name == "lightgbm":
        import lightgbm as lgb

        return lgb.LGBMClassifier(**params)

    if name == "xgboost":
        import xgboost as xgb

        return xgb.XGBClassifier(**params)

    if name == "catboost":
        from catboost import CatBoostClassifier

        return CatBoostClassifier(**params)

    if name in ("rf", "random_forest"):
        from sklearn.ensemble import RandomForestClassifier

        return RandomForestClassifier(**params)

    raise ValueError(f"不支持的模型: {name} (可选 lightgbm/xgboost/catboost/random_forest)")
