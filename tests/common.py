from .selenium_tools import *

config:dict = LoadData()['config']
located:dict = LoadData()['located']
headless:bool = config['headless']
download_path:str = os.path.abspath(r'download')

class Request:
    def Comfirm_status_code(self, url:str):
        '''確認 status code''' 
        status_code = session.get(url, timeout=2).status_code
        assert status_code == 200, f'status_code = {status_code}'

    def Comfirm_bycat_status(self):
        '''確認 status code''' 
        payload = json.dumps({"cat": "notebook"})
        status_code = session.post(config['bycat'], headers={'Content-Type': 'application/json'}, data=payload, timeout=5).status_code
        assert status_code == 200, f'status_code = {status_code}'

class Unit:
    def Laptops(self, web:Web, item:str):
        '''瀏覽商品''' 
        web.Get(config['demoblaze'])
        Request().Comfirm_bycat_status()
        web.Click(located['Laptops'])
        web.Click(item)
        web.Click(located['Add to cart'])
        web.switch_to_alert_accept()

    class Order:
        def Cart(self, web:Web, payment=True):
            '''加入購物車'''
            web.Click(located['Cart'])
            web.Click(located['Place Order'])
            if payment:
                web.Send_keys(located['name'], 'Charles')
                web.Send_keys(located['Credit card'], '1234567890')
            web.Click(located['Purchase'])        

        def Confirm_purchase(self, web:Web):
            '''確認購買成功'''
            assert web.Text(located['Thank you for your purchase!']) == 'Thank you for your purchase!', 'Purchase failed'
            allure.attach(web.Text(located['lead text-muted']), name="Checkout Information", attachment_type=allure.attachment_type.JSON)