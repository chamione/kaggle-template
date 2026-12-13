"""配置加载工具。

从 ``configs`` 目录加载 YAML 配置, 并通过属性访问 (``cfg.paths.raw``)。
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

#: 项目根目录 (本文件位于 src/kaggle_template/config.py, 向上两级)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "configs"


class Config(dict):
    """支持属性访问的字典, 嵌套字典同样可用 ``cfg.a.b`` 访问。"""

    def __getattr__(self, key: str) -> Any:
        try:
            value = self[key]
        except KeyError as exc:
            raise AttributeError(key) from exc
        return Config(value) if isinstance(value, dict) else value

    def __setattr__(self, key: str, value: Any) -> None:
        self[key] = value


def load_config(name: str = "default") -> Config:
    """加载 ``configs/<name>.yaml`` 并返回 :class:`Config`。"""
    path = CONFIG_DIR / f"{name}.yaml"
    with path.open("r", encoding="utf-8") as fh:
        return Config(yaml.safe_load(fh) or {})


def resolve_path(value: str) -> Path:
    """把相对路径解析为项目根目录下的路径。"""
    path = Path(value)
    return path if path.is_absolute() else PROJECT_ROOT / path


def resolve_paths(paths: Config) -> Config:
    """把 ``cfg.paths`` 下的所有字符串解析为绝对路径。"""
    return Config({key: resolve_path(val) for key, val in paths.items()})
