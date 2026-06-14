import allure

from ..pages.home_page import HomePage
from ..pages.product_page import ProductPage
from ..pages.cart_page import CartPage
from ..utils.api_client import check_status_code
from ..utils.data_loader import load_config

config = load_config()


@allure.epic("DemoBlaze E2E")
@allure.feature("負向測試")
@allure.title(
    "負向測試：未填寫付款資訊即點擊 Purchase (Negative Testing & Bug Reporting)"
)
@allure.description(
    """
1. 新增測試案例：執行「未填寫 Name 與 Credit Card 即點擊 Purchase」的動作。

2. 預期行為（模擬規格）：
   應顯示表單驗證錯誤訊息（如 inline 提示），不應彈出 Browser Alert。

3. 實際行為（Bug）：
   系統彈出 Browser Alert，提示 "Please fill out Name and Creditcard."，
   違反 UX 規格 — 詳見 Bug Report.pdf。

4. 測試預期結果：
   - alert_text 應為 None（無 Alert）→ 測試通過
   - alert_text 有值（出現 Alert） → 測試失敗，代表 Bug 仍存在
"""
)
def test_purchase_without_payment_info(chrome_driver):
    # Arrange：確認網站可正常連線
    assert check_status_code(config["demoblaze"]) == 200, "網站無法連線"

    # Act：瀏覽 Laptops 分類並選取商品
    home = HomePage(chrome_driver)
    home.navigate().go_to_laptops()

    product = ProductPage(chrome_driver)
    product.select("Sony vaio i5").add_to_cart()

    # Act：不填任何付款資訊，直接送出
    cart = CartPage(chrome_driver)
    cart.open().place_order()  # name=None, card=None

    # Assert：預期不應出現 Browser Alert（應為表單驗證錯誤）
    alert_text = cart.get_alert_text()
    assert alert_text is None, (
        f"[Bug] 出現 Browser Alert 而非表單驗證錯誤。\nAlert 內容：{alert_text}"
    )
