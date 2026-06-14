from selenium.webdriver.chrome.webdriver import WebDriver

from .base_page import Web
from ..utils.data_loader import load_config, load_locators

_config = load_config()
_locators = load_locators("home_locators.yaml")


class HomePage:
    """DemoBlaze 首頁操作。
    負責：導覽至首頁、進入商品分類。
    """

    def __init__(self, driver: WebDriver):
        self.web = Web(driver)

    def navigate(self) -> "HomePage":
        """進入首頁"""
        self.web.Get(_config["demoblaze"])
        return self

    def go_to_laptops(self) -> "HomePage":
        """點選 Laptops 分類"""
        self.web.Click(_locators["Laptops"])
        return self
