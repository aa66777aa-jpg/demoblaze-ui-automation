import functools
import os
from typing import Any

import yaml


class YamlLoadError(Exception):
    """YAML 檔案解析失敗。"""


def read_yaml(path: str) -> dict[str, Any]:
    """讀取並解析 YAML 檔案。"""
    with open(path, encoding="utf-8") as f:
        try:
            data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise YamlLoadError(f"path = {path}，{e}") from e
    if not isinstance(data, dict):
        raise YamlLoadError(f"path = {path}，預期頂層結構為 dict")
    return data


def _tests_dir() -> str:
    """回傳 tests/ 的絕對路徑。"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@functools.cache
def load_config() -> dict[str, Any]:
    """載入 tests/config.yaml（結果快取，避免重複讀檔）。"""
    return read_yaml(os.path.join(_tests_dir(), "config.yaml"))


@functools.cache
def load_locators(filename: str) -> dict[str, str]:
    """載入 tests/locators/<filename>（結果快取，避免重複讀檔）。"""
    return read_yaml(os.path.join(_tests_dir(), "locators", filename))
