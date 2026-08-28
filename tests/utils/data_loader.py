import functools
import os

import yaml


class YamlLoadError(Exception):
    """YAML 檔案解析失敗。"""


def read_yaml(path: str) -> dict:
    """讀取 YAML 檔案"""
    with open(path, encoding="utf-8") as f:
        try:
            data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise YamlLoadError(f"path = {path}，{e}") from e
    return data


def _tests_dir() -> str:
    """回傳 tests/ 的絕對路徑"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@functools.cache
def load_config() -> dict:
    """載入 tests/config.yaml（結果快取，避免重複讀檔）"""
    return read_yaml(os.path.join(_tests_dir(), "config.yaml"))


@functools.cache
def load_locators(filename: str) -> dict:
    """載入 tests/locators/<filename>.yaml（結果快取，避免重複讀檔）"""
    return read_yaml(os.path.join(_tests_dir(), "locators", filename))
