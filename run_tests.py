import pytest, os

if __name__ == "__main__":
    # 執行 pytest，並將報告資料輸出到 allure-results 結構中
    pytest.main([r"tests\cases"])
    
    # 產生並直接開啟 allure HTML 報告
    os.system("allure serve allure-results")