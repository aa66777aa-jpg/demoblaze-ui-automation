from selenium.webdriver.chrome.webdriver import WebDriver

from ..utils.data_loader import load_locators
from .base_page import Web

_locators = load_locators("product_locators.yaml")


class ProductPage:
    """商品頁面操作。
    負責：選擇商品、加入購物車並處理 Browser Alert。

    Note:
        商品名稱（如 "Sony vaio i5"）直接透過文字比對 XPath 動態定位，
        不需要在 YAML 中為每個商品維護一筆 locator。
    """

    def __init__(self, driver: WebDriver):
        self.web = Web(driver)

    def select(self, product_name: str) -> "ProductPage":
        """點選商品（透過商品名稱動態建立 XPath）"""
        xpath = f"//a[text()='{product_name}']"
        self.web.Click(xpath)
        return self

    def add_to_cart(self) -> "ProductPage":
        """點擊 Add to cart，並自動接受 Browser Alert"""
        self.web.Click(_locators["Add to cart"])
        self.web.switch_to_alert_accept()
        return self
