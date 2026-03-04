import os, pytest

if __name__ == "__main__":
    # 使用跨平台路徑執行 pytest，並將報告資料輸出到 allure-results
    test_dir = os.path.join("tests", "cases")
    pytest.main([test_dir])

    # 若非 CI 環境，則自動開啟報告以便預覽
    if not (os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS")):
        os.system("allure serve allure-results")