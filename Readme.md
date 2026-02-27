![demo](demo.gif)

# DemoBlaze Web UI Automation Testing

這是針對 DemoBlaze 網站撰寫的 UI 自動化測試專案，包含正向結帳流程與負向測試，並整合了 Allure Report 來展示測試結果。

## 📚 Allure Report

- **[Allure Report Link](https://lucent-pudding-ba3a4b.netlify.app/)**
- `Install Allure Report 3`：https://allurereport.org/docs/v3/install/
- `How to Generate a Report`：https://allurereport.org/docs/v3/generate-report/
- `How to View a Report`：https://allurereport.org/docs/v3/view-report/

## ⚙️ 環境與前置需求 (Prerequisites)

在執行此專案之前，請確保您的開發環境已安裝以下軟體：

- **Python 3.8+**
- **Google Chrome** 瀏覽器（因為測試腳本使用 Selenium 操控 Chrome）
- **Allure Commandline**（若要在本機檢視自動產生的測試報告，需安裝此工具。例如使用 `npm install -g allure`）

## 📦 依賴套件 (Dependencies)

本專案使用 Python 撰寫，主要的依賴套件如下：

- `selenium`：用於 Web 瀏覽器的自動化操作。
- `pytest`：做為主要的測試框架。
- `allure_python_commons`：用於生成 Allure 格式的測試報告。
- `requests`：用於 API 請求測試（如檢查網頁 status code）。
- `PyYAML`：用於讀取 `.yaml` 設定檔與定位器。

您可以使用以下指令一鍵安裝所有必備套件：

```bash
pip install -r requirements.txt
```

## 🚀 如何執行測試 (How to Run Tests)

安裝完相依套件後，您可以使用以下指令來執行所有自動化測試：

```bash
python run_tests.py
```

或者，也可以直接使用 `pytest` 執行並指定報告輸出的資料夾：

```bash
pytest tests/cases/test_Automation_QA_test.py --alluredir=allure-results
```

## 📊 如何產生與查看報告 (How to Generate Allure Report)

執行完測試後，如果您在本機安裝了 Allure，可以使用以下指令來產生並預覽報告：

```bash
allure serve allure-results
```

## 🎛️ 專案設定與常見調整 (Configuration & Settings)

本專案將設定檔與網頁元素定位器抽離，方便後續維護與修改：

- **`config.yaml`（一般設定）**：
  若要在執行測試時看到 Chrome 瀏覽器的實際操作畫面，請將 `headless: True` 改為 `headless: False`。
- **`located.yaml`（網頁元素定位器）**：
  日後若 DemoBlaze 網站的 UI 發生變動，只需要在此檔案中統一修改 XPath，而無須更動任何測試程式碼。

## 📁 專案架構與檔案說明 (Project Structure)

```text
MetAI-Interview/
├── allure-report/          # Allure 產生的 HTML 測試報告
├── allure-results/         # Allure 測試執行結果 (JSON 等格式)，供產生報告使用
├── logs/                   # 測試執行與系統運作的 Log 紀錄檔
├── tests/                  # 測試程式碼主目錄
│   ├── cases/              # 測試案例目錄
│   │   └── test_Automation_QA_test.py  # 主要的自動化測試腳本
│   ├── common.py           # 共用函式庫與通用協助工具 (Helpers)
│   ├── conftest.py         # Pytest 的共用 Fixtures 與生命週期設定
│   └── selenium_tools.py   # Selenium WebDriver 相關的進階封裝與操作工具
├── config.yaml             # 專案的環境變數與一般設定檔 (如 URL、帳密等)
├── located.yaml            # 網頁 UI 元素定位器 (Locators) 設定檔，集中管理 XPath/CSS Selector
├── pytest.ini              # Pytest 的核心行為設定檔 (如標記、日誌格式等)
├── run_tests.py            # 測試執行的入口腳本 (可能用來批次執行 pytest 並整合產生 allure)
├── Readme.md               # 專案說明文件 (目前所在檔案)
├── demo.gif                # 測試執行過程的展示動畫
├── QA Engineer Assessment_48hrs.pdf  # 評估任務的原始說明與需求文件
└── Bug Report.pdf          # Part 2: 負向測試與缺陷報告 (Negative Testing & Bug Reporting)
```
