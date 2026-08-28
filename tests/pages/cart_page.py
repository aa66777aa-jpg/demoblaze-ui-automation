import logging

import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.webdriver import WebDriver

from ..utils.data_loader import load_locators
from .base_page import Web

logger = logging.getLogger(__name__)

_locators = load_locators("cart_locators.yaml")


class CartPage:
    """購物車與結帳頁面操作。
    負責：開啟購物車、填寫訂單、驗證購買成功、取得 Alert 文字。
    """

    def __init__(self, driver: WebDriver):
        self.web = Web(driver)

    def open(self) -> "CartPage":
        """點擊 Cart 進入購物車頁面"""
        self.web.Click(_locators["Cart"])
        return self

    def place_order(
        self, name: str | None = None, card: str | None = None
    ) -> "CartPage":
        """開啟 Place Order 彈窗，填寫資料後點擊 Purchase。

        Args:
            name: 購買人姓名；None 表示不填（用於負向測試）。
            card: 信用卡號；None 表示不填（用於負向測試）。
        """
        self.web.Click(_locators["Place Order"])
        if name is not None:
            self.web.Send_keys(_locators["name"], name)
        if card is not None:
            self.web.Send_keys(_locators["Credit card"], card)
        self.web.Click(_locators["Purchase"])
        return self

    def assert_purchase_success(self) -> None:
        """驗證出現成功訊息，並將訂單資訊附加至 Allure 報告"""
        message = self.web.Text(_locators["Thank you for your purchase!"])
        assert message == "Thank you for your purchase!", (
            f"Purchase failed — 實際訊息：{message}"
        )

        checkout_info = self.web.Text(_locators["lead text-muted"])
        logger.warning(f"Checkout Information: {checkout_info}")
        allure.attach(
            checkout_info,
            name="Checkout Information",
            attachment_type=allure.attachment_type.TEXT,
        )

    def get_alert_text(self) -> str | None:
        """取得 Browser Alert 文字。

        Returns:
            Alert 文字字串；若無 Alert 則回傳 None。

        Note:
            此方法用於負向測試驗證：
            - 若回傳 None  → 表現符合規格（表單驗證錯誤），測試通過。
            - 若回傳文字  → 出現 Browser Alert，屬 Bug，測試失敗。
        """
        try:
            return self.web.Get_alert_text()
        except TimeoutException:
            logger.info("get_alert_text — 無 Alert 出現，回傳 None")
            return None
