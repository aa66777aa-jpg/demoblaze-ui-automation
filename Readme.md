# DemoBlaze Web UI Automation Testing

這是針對 DemoBlaze 網站撰寫的 UI 自動化測試專案，包含正向結帳流程與負向測試，並整合了 Allure Report 來展示測試結果。

## ⚙️ 環境與前置需求 (Prerequisites)

在執行此專案之前，請確保您的開發環境已安裝以下軟體：

- **Python 3.10+**
- **Google Chrome** 瀏覽器（因為測試腳本使用 Selenium 操控 Chrome）
- **uv**（本專案使用 uv 管理 Python 環境與套件，安裝方式詳見下方）
- **Allure Commandline**（若要在本機檢視自動產生的測試報告，需安裝此工具。Windows 推薦使用 `scoop install allure`，詳細安裝方式請參考下方 Allure Report 章節）

### 安裝 uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

## 📦 依賴套件 (Dependencies)

本專案使用 Python 撰寫，主要的依賴套件如下（版本由 `uv.lock` 鎖定）：

- `selenium==4.41.0`：用於 Web 瀏覽器的自動化操作。
- `pytest==9.0.2`：做為主要的測試框架。
- `allure-pytest==2.15.3`：用於生成 Allure 格式的測試報告。
- `requests==2.32.5`：用於 API 請求測試（如檢查網頁 status code）。
- `PyYAML==6.0.3`：用於讀取 `.yaml` 設定檔與定位器。

使用 uv 安裝所有依賴套件：

```bash
uv sync
```

> **備用方式**：若未安裝 uv，亦可使用 `pip install -r requirements.txt` 安裝套件，但建議優先使用 uv 以確保版本一致性。

## 🚀 如何執行測試 (How to Run Tests)

安裝完相依套件後，可使用以下任一方式執行測試：

```bash
# 直接執行
uv run python -m pytest

# 使用 Makefile（推薦）
make test
```

### Makefile 常用指令

| 指令 | 說明 |
|------|------|
| `make help` | 顯示所有可用指令 |
| `make test` | 執行所有測試 |
| `make lint` | 用 ruff 檢查並格式化程式碼 |
| `make report` | 以本機瀏覽器開啟 Allure 報告 |
| `make update` | 更新 uv 本身 |
| `make all` | 依序執行 update → lint → test → report |

## 📚 Allure Report

- `Install Allure Report 3`：https://allurereport.org/docs/v3/install/
- `How to Generate a Report`：https://allurereport.org/docs/v3/generate-report/
- `How to View a Report`：https://allurereport.org/docs/v3/view-report/

## 📊 如何產生與查看測試報告 (How to Generate & View Allure Report)

### 💻 本機執行 (Local Environment)

執行測試後，結果會輸出至 `allure-results` 資料夾。若要在瀏覽器中開啟報告，請另外執行：

```bash
# 執行測試
make test

# 開啟 Allure 報告（測試完成後單獨執行）
make report
```

### ☁️ GitHub Actions 執行 (CI Environment)

本專案已設定 GitHub Actions（見 `.github/workflows/main.yml`）。觸發條件如下：

- 程式碼推送（Push）到 `main` 分支
- 發起 Pull Request 至 `main` 分支
- 手動於 GitHub Actions 頁面觸發（`workflow_dispatch`）

CI 流程會在 **Windows** 雲端環境（`windows-latest`）中依序執行：

1. 安裝 uv 並同步依賴套件
2. 自動抓取並安裝最新版 Allure CLI
3. 執行所有測試（即使測試失敗也繼續）
4. 產生 Allure HTML 報告
5. **自動部署報告至 GitHub Pages**（僅限推送到 `main` 分支時）

> **注意**：GitHub Pages 部署僅在推送到 `main` 分支時觸發，PR 只會執行測試與產生報告，但不會部署。

## 🎛️ 專案設定與常見調整 (Configuration & Settings)

本專案將設定檔與網頁元素定位器抽離，方便後續維護與修改：

- **`tests/config.yaml`（一般設定）**：
  若要在執行測試時看到 Chrome 瀏覽器的實際操作畫面，請將 `headless: True` 改為 `headless: False`。
- **`tests/locators/`（網頁元素定位器目錄）**：
  定位器依頁面拆分為獨立的 YAML 檔（`home_locators.yaml`、`product_locators.yaml`、`cart_locators.yaml`）。
  日後若 DemoBlaze 網站的 UI 發生變動，只需修改對應頁面的 YAML 檔，而無須更動任何測試程式碼。

## 🧪 測試案例清單 (Test Scenarios)

本專案主要針對評估任務，實作了兩個主要的自動化測試案例：

1. **正向結帳流程 (Part 1: Automation Implementation)**：`tests/cases/test_purchase_flow.py`
   - 瀏覽 Laptops 分類的 "Sony vaio i5" 並且加入購物車。
   - 正確處理與關閉原生的 Browser Alert。
   - 進入 Cart 頁面結帳，填寫購買人資訊並完成購買。
   - 驗證 "Thank you for your purchase!" 成功訊息，並將訂單資訊附加至 Allure 報告。

2. **負向測試 (Part 2: Negative Testing & Bug Reporting)**：`tests/cases/test_negative_cases.py`
   - 模擬未填寫必要表單資訊即點擊購買的行為。
   - 驗證系統防呆機制與未預期彈窗（Alert）的反常行為，產生報告並已記錄於附加的文件中。

## 📁 專案架構與檔案說明 (Project Structure)

本專案採用 **Page Object Model (POM)** 架構，將頁面操作、元素定位器與測試邏輯完全分離。

```text
MetAI-Interview/
├── .github/                    # GitHub 相關設定
│   └── workflows/
│       └── main.yml            # GitHub Actions CI/CD 工作流程設定檔
├── allure-results/             # 執行測試後自動生成之 Allure 原始數據（不納入版控）
├── allure-report/              # CI 產生之 Allure HTML 報告（部署至 GitHub Pages）
├── logs/                       # 測試執行的 Log 紀錄檔（由 pytest.ini 控制輸出路徑）
├── tests/                      # 測試程式碼主目錄
│   ├── cases/                  # 測試案例目錄
│   │   ├── test_purchase_flow.py     # Part 1：正向結帳流程測試
│   │   └── test_negative_cases.py   # Part 2：負向測試（表單驗證 Bug）
│   ├── pages/                  # Page Object Model 頁面操作層
│   │   ├── base_page.py        # Selenium WebDriver 底層封裝（Web 基底類別）
│   │   ├── home_page.py        # 首頁操作（分類導覽等）
│   │   ├── product_page.py     # 商品頁面操作（選取商品、加入購物車）
│   │   └── cart_page.py        # 購物車與結帳頁面操作（下單、驗證成功訊息）
│   ├── locators/               # 網頁 UI 元素定位器（依頁面分類）
│   │   ├── home_locators.yaml
│   │   ├── product_locators.yaml
│   │   └── cart_locators.yaml
│   ├── utils/                  # 共用工具模組
│   │   ├── data_loader.py      # 讀取 config.yaml 與 locators YAML
│   │   ├── api_client.py       # API 請求工具（如檢查網頁 status code）
│   │   ├── time_utils.py       # 時間格式化工具
│   │   └── file_utils.py       # 檔案操作工具
│   ├── conftest.py             # Pytest 的共用 Fixtures 與 WebDriver 生命週期設定
│   └── config.yaml             # 專案設定檔（URL、headless 模式等）
├── pyproject.toml              # 專案元資料與 Python 依賴套件定義（主要套件管理）
├── pytest.ini                  # Pytest 的核心行為設定檔（日誌格式、allure 路徑等）
├── uv.lock                     # uv 鎖定檔案（確保所有環境使用相同版本）
├── requirements.txt            # 備用 Pip 套件清單（pip 使用者適用）
├── Makefile                    # 常用指令自動化 (test / lint / report 等)
├── Readme.md                   # 專案說明文件（目前所在檔案）
├── demo.gif                    # 測試執行過程的展示動畫
├── QA Engineer Assessment_48hrs.pdf  # 評估任務的原始說明與需求文件
└── Bug Report.pdf              # Part 2：負向測試與缺陷報告
```

## 🎬 示範動畫 (Demo)

![demo](demo.gif)
