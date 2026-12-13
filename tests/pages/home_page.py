from __future__ import annotations

import allure
from selenium.webdriver.chrome.webdriver import WebDriver

from ..utils.data_loader import load_config, load_locators
from .base_page import Web

_config = load_config()
_locators = load_locators("home_locators.yaml")


class HomePage:
    """DemoBlaze 首頁操作。
    負責：導覽至首頁、切換商品分類並同步等待 AJAX 列表刷新。
    """

    def __init__(self, driver: WebDriver) -> None:
        self.web = Web(driver)

    @allure.step("前往 DemoBlaze 首頁")
    def navigate(self) -> HomePage:
        """開啟首頁並等待初始商品卡片渲染完成。"""
        self.web.get(_config["demoblaze"])
        self.web.find_visible(_locators["product_cards"])
        return self

    @allure.step("點選 Laptops 分類並等待商品列表更新")
    def go_to_laptops(self) -> HomePage:
        """點選 Laptops 分類，透過舊 DOM 元素失效（staleness）確認 AJAX 刷新完成。"""
        old_first_card = self.web.find_visible(_locators["product_cards"])
        self.web.click(_locators["laptops_category"])
        self.web.wait_until_stale(old_first_card)
        self.web.find_visible(_locators["product_cards"])
        return self
