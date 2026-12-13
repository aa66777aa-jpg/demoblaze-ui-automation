import allure
from selenium.webdriver.chrome.webdriver import WebDriver

from ..pages.cart_page import CartPage
from ..utils.data_loader import load_config

config = load_config()


@allure.epic("DemoBlaze E2E")
@allure.feature("購物流程")
@allure.severity(allure.severity_level.CRITICAL)
@allure.title("正向測試：完整商品購買與結帳流程 (Sony vaio i5)")
@allure.description(
    """
1. 瀏覽商品：進入首頁，點選 "Laptops" 分類，並選擇 "Sony vaio i5"。
2. 加入購物車：點擊 "Add to cart"，並正確處理與關閉 Browser Alert。
3. 結帳流程：進入 Cart，點擊 Place Order，填寫 Name 與 Credit Card，點擊 Purchase。
4. 結果驗證：確認出現 "Thank you for your purchase!" 成功訊息，
   並獨立解析畫面上的訂單 Id 與 Amount 進行驗證與報告輸出。
"""
)
def test_purchase_sony_vaio_i5(product_in_cart: WebDriver) -> None:
    # Arrange：準備購物車 Page Object 與測試資料（商品已由 product_in_cart fixture 加入購物車）
    cart = CartPage(product_in_cart)
    buyer_name: str = config["purchase"]["name"]
    credit_card: str = config["purchase"]["card"]
    expected_amount: str = config["purchase"]["expected_amount"]

    # Act：開啟購物車並填寫完整付款資料送出訂單
    cart.open().place_order(name=buyer_name, card=credit_card)

    # Assert：驗證成功訊息、解析訂單 Id 與金額並輸出至 Console 與 Allure
    receipt = cart.assert_purchase_success(expected_amount=expected_amount)
    assert receipt.order_id.isdigit(), f"訂單 Id 格式異常：{receipt.order_id}"
