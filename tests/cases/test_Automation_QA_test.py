import allure
from ..common import Web, Request, Unit, config, located


@allure.title("自動化測試腳本 (Automation Implementation)")
@allure.description(
    """
1. 瀏覽商品:進入首頁,點選 "Laptops" 分類,並選擇 "Sony vaio i5"。
2. 加入購物車:
○ 點擊 "Add to cart"。
○ 注意:系統會彈出一個 Browser Alert (瀏覽器原生彈窗),請在腳本中正確處理
並關閉它。
3. 結帳流程:
○ 進入 "Cart" 頁面。
○ 點擊 "Place Order"。
○ 在彈出的表單中填寫 Name 與 Credit Card (其他欄位可選填或不填)。
○ 點擊 "Purchase"。
4. 結果驗證:
○ 確認出現 "Thank you for your purchase!" 的成功訊息。
○ (加分題) 擷取畫面上的 "Id" 與 "Amount",並將其輸出至 Console log 或測試報
告中。
"""
)
def test_Part_1(Web_Chrome):
    web = Web(Web_Chrome)
    Request().Confirm_status_code(config["demoblaze"])
    Unit().Laptops(web, located["Sony vaio i5"])
    Unit().Order().Cart(web)
    Unit().Order().Confirm_purchase(web)


@allure.title("負向測試與缺陷報告 (Negative Testing & Bug Reporting)")
@allure.description(
    """
1. 新增測試案例:請在您的自動化專案中新增一個 Test Case,執行「未填寫 Name 與
Credit Card 即點擊 Purchase」的動作。
2. 撰寫 Bug Report:由於 DemoBlaze 目前的行為是「彈出 Browser Alert」,這違反了上
述的模擬規格。請針對此行為撰寫一份 Bug Report。
"""
)
def test_Part_2(Web_Chrome):
    web = Web(Web_Chrome)
    Request().Confirm_status_code(config["demoblaze"])
    Unit().Laptops(web, located["Sony vaio i5"])
    Unit().Order().Cart(web, payment=False)
    alert_text = web.Get_alert_text()
    assert alert_text is None, alert_text
