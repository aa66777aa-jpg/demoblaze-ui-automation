import allure
import pytest
from selenium.webdriver.chrome.webdriver import WebDriver

from ..pages.cart_page import CartPage
from ..utils.data_loader import load_config

config = load_config()


@allure.epic("DemoBlaze E2E")
@allure.feature("負向測試與表單驗證")
@allure.severity(allure.severity_level.MINOR)
@allure.issue(
    "Bug Report.pdf",
    "BUG-001: 結帳表單未填必填欄位時顯示原生 Browser Alert 而非欄位下方紅字提示",
)
@allure.title("負向測試：結帳必填欄位缺漏驗證 — {scenario}")
@allure.description(
    """
情境模擬規格：
「當使用者在結帳表單未填寫必填欄位時，錯誤提示應以紅色文字直接顯示在該輸入框下方。
  系統不應使用瀏覽器原生的 Alert 彈窗來顯示錯誤。」

測試覆蓋情境：
1. Name 與 Credit Card 皆未填寫
2. 僅填寫 Name、未填寫 Credit Card
3. 未填寫 Name、僅填寫 Credit Card

已知缺陷狀態：
目前 DemoBlaze 針對上述三種必填缺漏皆會彈出原生 Browser Alert ("Please fill out Name and Creditcard.")，
故以 @pytest.mark.xfail(strict=True) 標記為已知缺陷；一旦未來前端修復為 inline 紅字提示，strict=True 將自動提醒更新測試。
"""
)
@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="已知缺陷 BUG-001：未填必填欄位時彈出原生 Browser Alert，違反 inline 紅字提示規格（詳見 Bug Report.pdf）",
)
@pytest.mark.parametrize(
    ("scenario", "name", "card"),
    [
        ("Name 與 Credit Card 皆未填寫", None, None),
        ("僅填寫 Name、未填寫 Credit Card", config["purchase"]["name"], None),
        ("未填寫 Name、僅填寫 Credit Card", None, config["purchase"]["card"]),
    ],
    ids=[
        "missing_both_name_and_card",
        "missing_card_only",
        "missing_name_only",
    ],
)
def test_purchase_with_missing_required_fields(
    product_in_cart: WebDriver,
    scenario: str,
    name: str | None,
    card: str | None,
) -> None:
    # Arrange：準備購物車 Page Object（商品已由 product_in_cart fixture 加入購物車）
    del scenario
    cart = CartPage(product_in_cart)

    # Act：以缺漏必填欄位的組合送出結帳表單
    cart.open().place_order(name=name, card=card)

    # Assert：依 UX 規格不應彈出原生 Browser Alert
    alert_text = cart.get_alert_text()
    assert alert_text is None, (
        f"[BUG-001] 出現原生 Browser Alert 而非輸入框下方紅色錯誤提示。Alert 內容：{alert_text}"
    )
