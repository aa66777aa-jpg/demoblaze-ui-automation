from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.webdriver import WebDriver
import pytest
from .common import download_path, headless


def Chrome() -> WebDriver:
    options = ChromeOptions()

    prefs = {
        "credentials_enable_service": False,  # 禁用憑證服務，防止保存密碼提示
        "profile.password_manager_enabled": False,  # 禁用密碼管理器
        "profile.password_manager_leak_detection": False,  # 禁用密碼洩露檢測
        "download.default_directory": download_path,  # 指定到某一個下載路徑
        "download.prompt_for_download": False,  # 是否在下載時彈出「另存新檔」對話框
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
def Web_Chrome():
    web = Chrome()
    yield web
    if not headless:
        breakpoint()
    web.quit()
