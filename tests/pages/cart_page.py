from __future__ import annotations

import logging
import re
from dataclasses import dataclass

import allure
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.webdriver import WebDriver

from ..utils.data_loader import load_locators
from .base_page import Web

logger = logging.getLogger(__name__)
_locators = load_locators("cart_locators.yaml")

_ORDER_ID_PATTERN = re.compile(r"Id:\s*(\d+)")
_AMOUNT_PATTERN = re.compile(r"Amount:\s*([^\r\n]+)")


@dataclass(frozen=True)
class OrderReceipt:
    """結帳成功彈窗解析出的訂單摘要。"""

    order_id: str
    amount: str
    raw_text: str


class CartPage:
    """購物車與結帳頁面操作。
    負責：開啟購物車、填寫訂單、解析並驗證購買成功資訊、取得 Alert 文字。
    """

    def __init__(self, driver: WebDriver) -> None:
        self.web = Web(driver)

    @allure.step("進入 Cart 購物車頁面")
    def open(self) -> CartPage:
        """點擊導覽列 Cart 並等待購物車商品列載入完成。"""
        self.web.click(_locators["cart_nav"])
        self.web.find_visible(_locators["cart_rows"])
        return self

    @allure.step("開啟 Place Order 並送出表單 (name={name}, card={card})")
    def place_order(self, name: str | None = None, card: str | None = None) -> CartPage:
        """開啟 Place Order 彈窗，依參數填寫欄位後點擊 Purchase。

        Args:
            name: 購買人姓名；None 表示不填（用於負向測試）。
            card: 信用卡號；None 表示不填（用於負向測試）。
        """
        self.web.click(_locators["place_order_button"])
        if name is not None:
            self.web.send_keys(_locators["name_input"], name)
        if card is not None:
            self.web.send_keys(_locators["card_input"], card)
        self.web.click(_locators["purchase_button"])
        return self

    @allure.step("驗證購買成功訊息並擷取訂單 Id 與 Amount")
    def assert_purchase_success(
        self, expected_amount: str | None = None
    ) -> OrderReceipt:
        """驗證購買成功標題、解析 Id 與 Amount 輸出至 Console 與 Allure 報告。"""
        message = self.web.text(_locators["success_heading"])
        assert message == "Thank you for your purchase!", (
            f"Purchase failed — 實際訊息：{message}"
        )

        checkout_info = self.web.text(_locators["checkout_info"])
        id_match = _ORDER_ID_PATTERN.search(checkout_info)
        amount_match = _AMOUNT_PATTERN.search(checkout_info)

        assert id_match is not None, f"無法從結帳資訊解析 Id：\n{checkout_info}"
        assert amount_match is not None, f"無法從結帳資訊解析 Amount：\n{checkout_info}"

        order_id = id_match.group(1).strip()
        amount = amount_match.group(1).strip()

        if expected_amount is not None:
            assert amount == expected_amount, (
                f"結帳金額不符 — 預期：{expected_amount}，實際：{amount}"
            )

        summary = f"Id: {order_id}\nAmount: {amount}"
        logger.info(f"Order Captured — Id={order_id}, Amount={amount}")

        allure.attach(
            summary,
            name="Order Summary (Id & Amount)",
            attachment_type=allure.attachment_type.TEXT,
        )
        allure.attach(
            checkout_info,
            name="Full Checkout Information",
            attachment_type=allure.attachment_type.TEXT,
        )
        self.web.screenshot("purchase_success")

        return OrderReceipt(
            order_id=order_id,
            amount=amount,
            raw_text=checkout_info,
        )

    @allure.step("檢查是否出現瀏覽器原生 Alert")
    def get_alert_text(self, timeout: int = 3) -> str | None:
        """嘗試讀取 Browser Alert 文字；若逾時未出現則回傳 None。"""
        try:
            alert_text = self.web.get_alert_text(timeout=timeout)
            allure.attach(
                alert_text,
                name="Unexpected Browser Alert Text",
                attachment_type=allure.attachment_type.TEXT,
            )
            return alert_text
        except TimeoutException:
            logger.info("get_alert_text — 無 Alert 出現，回傳 None")
            return None
