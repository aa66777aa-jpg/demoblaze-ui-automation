from __future__ import annotations

import logging

import allure
from selenium.webdriver.chrome.webdriver import WebDriver

from ..utils.data_loader import load_locators
from .base_page import Web

logger = logging.getLogger(__name__)
_locators = load_locators("product_locators.yaml")


class ProductPage:
    """商品列表與明細頁操作。
    負責：依商品名稱進入明細頁、加入購物車並處理瀏覽器原生 Alert。
    """

    def __init__(self, driver: WebDriver) -> None:
        self.web = Web(driver)

    @allure.step("選擇商品：{product_name}")
    def select(self, product_name: str) -> ProductPage:
        """透過 YAML 樣板定位器帶入商品名稱並點擊進入商品明細頁。"""
        xpath = _locators["product_link"].format(product_name=product_name)
        self.web.click(xpath)
        return self

    @allure.step("點擊 Add to cart 並關閉提示彈窗")
    def add_to_cart(self) -> ProductPage:
        """點擊 Add to cart，讀取並關閉原生 Browser Alert。"""
        self.web.click(_locators["add_to_cart"])
        alert_text = self.web.get_alert_text()
        logger.info(f"Add to cart alert confirmed: {alert_text}")
        return self
