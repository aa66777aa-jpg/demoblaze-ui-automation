import allure

from ..pages.cart_page import CartPage
from ..utils.api_client import check_status_code
from ..utils.data_loader import load_config

config = load_config()


@allure.epic("DemoBlaze E2E")
@allure.feature("購物流程")
@allure.title("正向測試：完整購物流程 (Automation Implementation)")
@allure.description(
    """
1. 瀏覽商品：進入首頁，點選 "Laptops" 分類，並選擇 "Sony vaio i5"。
2. 加入購物車：點擊 "Add to cart"，並正確處理 Browser Alert。
3. 結帳流程：進入 Cart，點擊 Place Order，填寫 Name 與 Credit Card，點擊 Purchase。
4. 結果驗證：確認出現 "Thank you for your purchase!" 的成功訊息。
   (加分題) 將 Id 與 Amount 輸出至 Allure 報告。
"""
)
def test_purchase_sony_vaio_i5(product_in_cart):
    # Arrange：確認網站可正常連線
    assert check_status_code(config["demoblaze"]) == 200, "網站無法連線"

    # Act：結帳（商品已由 product_in_cart fixture 加入購物車）
    cart = CartPage(product_in_cart)
    cart.open().place_order(
        name=config["purchase"]["name"],
        card=config["purchase"]["card"],
    )

    # Assert
    cart.assert_purchase_success()
