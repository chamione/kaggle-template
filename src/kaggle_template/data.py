"""数据加载模块。"""
from __future__ import annotations

import logging

import pandas as pd

from .config import Config

log = logging.getLogger(__name__)


def load_train_test(cfg: Config, paths: Config) -> tuple[pd.DataFrame, pd.DataFrame]:
    """加载原始 train/test 数据。"""
    train_path = paths.raw / cfg.data.train_file
    test_path = paths.raw / cfg.data.test_file

    train = pd.read_csv(train_path)
    test = pd.read_csv(test_path)

    log.info("训练集: %s, 测试集: %s", train.shape, test.shape)
    return train, test
