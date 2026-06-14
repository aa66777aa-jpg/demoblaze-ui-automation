import os
import yaml


def read_yaml(path: str) -> dict:
    """讀取 YAML 檔案"""
    with open(path, encoding="utf-8") as f:
        try:
            data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise Exception(e)
    return data


def _tests_dir() -> str:
    """回傳 tests/ 的絕對路徑"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_config() -> dict:
    """載入 tests/config.yaml"""
    return read_yaml(os.path.join(_tests_dir(), "config.yaml"))


def load_locators(filename: str) -> dict:
    """載入 tests/locators/<filename>.yaml"""
    return read_yaml(os.path.join(_tests_dir(), "locators", filename))
