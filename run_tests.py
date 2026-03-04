import os, pytest

if __name__ == "__main__":
    # 使用跨平台路徑執行 pytest，並將報告資料輸出到 allure-results
    test_dir = os.path.join("tests", "cases")
    pytest.main([test_dir, "--alluredir=allure-results"])

    # 統一產生靜態 Allure 測試報告到 allure-report 資料夾
    if os.path.isdir("allure-results") and os.listdir("allure-results"):
        os.system("allure generate allure-results -o allure-report --clean")

        # 若非 CI 環境，則自動開啟報告以便預覽
        if not (os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS")):
            os.system("allure open allure-report")