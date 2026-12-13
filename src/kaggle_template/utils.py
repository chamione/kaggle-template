"""通用工具: 日志、随机种子、计时、模型存取。"""
from __future__ import annotations

import logging
import random
import sys
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np


def setup_logging(level: int = logging.INFO) -> None:
    """配置全局日志格式。"""
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
    )


def seed_everything(seed: int) -> None:
    """固定随机种子, 保证结果可复现。"""
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch

        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


class Timer:
    """上下文计时器: ``with Timer() as t: ...`` 之后读取 ``t.elapsed``。"""

    def __enter__(self) -> Timer:
        self.start = time.perf_counter()
        return self

    def __exit__(self, *exc: Any) -> None:
        self.elapsed = time.perf_counter() - self.start


def save_pickle(obj: Any, path: Path) -> None:
    """保存对象到 pickle 文件 (自动创建目录)。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(obj, path)


def load_pickle(path: Path) -> Any:
    """从 pickle 文件加载对象。"""
    return joblib.load(path)
