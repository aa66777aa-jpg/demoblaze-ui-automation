import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.webdriver import WebDriver

from .utils.data_loader import load_config


def _build_chrome_driver() -> WebDriver:
    """建立並設定 Chrome WebDriver。
    設定值從 config.yaml 讀取（headless、download_path 等）。
    """
    config = load_config()
    headless: bool = config["headless"]
    download_path: str = os.path.abspath("download")

    options = ChromeOptions()
    prefs = {
        "credentials_enable_service": False,  # 禁用憑證服務，防止保存密碼提示
        "profile.password_manager_enabled": False,  # 禁用密碼管理器
        "profile.password_manager_leak_detection": False,
        "download.default_directory": download_path,  # 指定下載路徑
        "download.prompt_for_download": False,  # 不彈出另存新檔對話框
    }
    options.add_experimental_option("prefs", prefs)
    options.add_argument("--start-maximized")

    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

    return webdriver.Chrome(options=options)


@pytest.fixture()
def chrome_driver() -> WebDriver:
    """提供 Chrome WebDriver，測試結束後自動關閉瀏覽器。"""
    driver = _build_chrome_driver()
    yield driver
    driver.quit()
