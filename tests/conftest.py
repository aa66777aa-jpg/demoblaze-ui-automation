import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.webdriver import WebDriver

from .pages.home_page import HomePage
from .pages.product_page import ProductPage
from .utils.data_loader import load_config
from .utils.file_utils import rmtree_download

_DOWNLOAD_PATH = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "download")
)


def _build_chrome_driver() -> WebDriver:
    """建立並設定 Chrome WebDriver。
    設定值從 config.yaml 讀取（headless、download_path 等）。
    """
    config = load_config()
    headless: bool = config["headless"]

    options = ChromeOptions()
    prefs = {
        "credentials_enable_service": False,  # 禁用憑證服務，防止保存密碼提示
        "profile.password_manager_enabled": False,  # 禁用密碼管理器
        "profile.password_manager_leak_detection": False,
        "download.default_directory": _DOWNLOAD_PATH,  # 指定下載路徑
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
    """提供 Chrome WebDriver，測試結束後自動關閉瀏覽器並清除下載資料夾。"""
    driver = _build_chrome_driver()
    yield driver
    try:
        driver.quit()
    finally:
        rmtree_download(_DOWNLOAD_PATH)


@pytest.fixture()
def product_in_cart(chrome_driver: WebDriver):
    """共用前置：導覽至 Laptops、選取商品並加入購物車後，回傳 driver。

    兩個測試案例的前半段步驟完全相同，抽出避免重複。
    """
    config = load_config()
    product_name: str = config["purchase"]["product"]

    home = HomePage(chrome_driver)
    home.navigate().go_to_laptops()

    product = ProductPage(chrome_driver)
    product.select(product_name).add_to_cart()

    return chrome_driver
