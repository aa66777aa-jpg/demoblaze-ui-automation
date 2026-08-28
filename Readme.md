# DemoBlaze Web UI Automation Testing

這是針對 DemoBlaze 網站撰寫的 UI 自動化測試專案，包含正向結帳流程與負向測試，並整合了 Allure Report 來展示測試結果。

![demo](demo.gif)

---

## ⚡ Quick Start

```bash
# 1. 安裝依賴套件
uv sync

# 2. 執行所有測試
just test

# 3. 開啟 Allure 報告
just report
```

> 沒有 `uv`？請先參考下方 [環境與前置需求](#️-環境與前置需求-prerequisites)。

---

## ⚙️ 環境與前置需求 (Prerequisites)

在執行此專案之前，請確保您的開發環境已安裝以下軟體：

- **Python 3.10+**
- **Google Chrome** 瀏覽器（測試腳本使用 Selenium 操控 Chrome）
- **uv**（本專案使用 uv 管理 Python 環境與套件，安裝方式詳見下方）
- **Allure Commandline**（若要在本機檢視測試報告，需安裝此工具）
- **just**（本專案使用 just 作為任務執行工具，取代 Makefile）

### 安裝 uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 安裝 Allure CLI

```bash
# macOS (Homebrew)
brew install allure

# Windows (Scoop)
scoop install allure
```

> 詳細安裝說明請參考 [Allure 官方文件](https://allurereport.org/docs/v3/install/)。

### 安裝 just

```bash
# macOS (Homebrew)
brew install just

# Windows (Scoop)
scoop install just

# Windows (winget)
winget install --id Casey.Just
```

> 詳細安裝說明請參考 [just 官方文件](https://github.com/casey/just#installation)。

---

## 📦 依賴套件 (Dependencies)

主要套件如下（版本由 `uv.lock` 鎖定）：

| 套件 | 版本 | 用途 |
|------|------|------|
| `selenium` | 4.41.0 | Web 瀏覽器自動化操作 |
| `pytest` | 9.0.2 | 主要測試框架 |
| `allure-pytest` | 2.15.3 | 生成 Allure 格式測試報告 |
| `requests` | 2.32.5 | API 請求（如檢查 status code） |
| `PyYAML` | 6.0.3 | 讀取 `.yaml` 設定檔與定位器 |

```bash
uv sync
```

> **備用方式**：若未安裝 uv，可使用 `pip install -r requirements.txt`，但建議優先使用 uv 確保版本一致性。

---

## 🚀 如何執行測試 (How to Run Tests)

```bash
# 直接執行
uv run python -m pytest

# 使用 Justfile（推薦）
just test
```

### Justfile 常用指令

| 指令 | 說明 |
|------|------|
| `just help` | 顯示所有可用指令 |
| `just test` | 執行所有測試 |
| `just lint` | 用 ruff 檢查並格式化程式碼 |
| `just report` | 以本機瀏覽器開啟 Allure 報告 |
| `just update` | 更新 uv 本身 |
| `just all` | 依序執行 update → lint → test → report |

---

## 📊 Allure 測試報告 (Allure Report)

### 💻 本機執行

執行測試後，結果會輸出至 `allure-results` 資料夾。

```bash
# 執行測試並開啟報告
just test
just report
```

### ☁️ GitHub Actions（CI 環境）

- **線上報告**：https://aa66777aa-jpg.github.io/MetAI-Interview/

本專案已設定 GitHub Actions（見 `.github/workflows/main.yml`），觸發條件如下：

- 推送（Push）到 `main` 分支
- 發起 Pull Request 至 `main` 分支
- 手動於 GitHub Actions 頁面觸發（`workflow_dispatch`）

CI 流程在 **Windows** 雲端環境（`windows-latest`）中依序執行：

1. 安裝 uv 並同步依賴套件
2. 自動抓取並安裝最新版 Allure CLI
3. 執行所有測試（即使測試失敗也繼續）
4. 產生 Allure HTML 報告
5. **自動部署報告至 GitHub Pages**（僅限推送到 `main` 分支）

> **注意**：GitHub Pages 部署僅在推送到 `main` 分支時觸發，PR 只會執行測試與產生報告，不會部署。

### 參考文件

- [Install Allure Report 3](https://allurereport.org/docs/v3/install/)
- [How to Generate a Report](https://allurereport.org/docs/v3/generate-report/)
- [How to View a Report](https://allurereport.org/docs/v3/view-report/)

---

## 🎛️ 專案設定與常見調整 (Configuration)

本專案將設定檔與網頁元素定位器抽離，方便後續維護：

- **`tests/config.yaml`**：若要在執行時看到 Chrome 瀏覽器的實際操作畫面，請將 `headless: True` 改為 `headless: False`。
- **`tests/locators/`**：定位器依頁面拆分為獨立的 YAML 檔（`home_locators.yaml`、`product_locators.yaml`、`cart_locators.yaml`）。日後若 DemoBlaze 的 UI 發生變動，只需修改對應的 YAML 檔，無須更動測試程式碼。

---

## 🧪 測試案例清單 (Test Scenarios)

### Part 1：正向結帳流程 — `tests/cases/test_purchase_flow.py`

- 瀏覽 Laptops 分類的 "Sony vaio i5" 並加入購物車
- 正確處理與關閉原生 Browser Alert
- 進入 Cart 頁面填寫購買人資訊並完成購買
- 驗證 "Thank you for your purchase!" 成功訊息，並將訂單資訊附加至 Allure 報告

### Part 2：負向測試 — `tests/cases/test_negative_cases.py`

- 模擬未填寫必要表單資訊即點擊購買的行為
- 驗證系統防呆機制與未預期彈窗（Alert）的反常行為，結果已記錄於附加的 Bug Report 文件中

---

## 📁 專案架構 (Project Structure)

本專案採用 **Page Object Model (POM)** 架構，將頁面操作、元素定位器與測試邏輯完全分離。

```text
MetAI-Interview-main/
├── .github/
│   └── workflows/
│       └── main.yml                  # GitHub Actions CI/CD 工作流程
├── allure-results/                   # 執行測試後自動生成之 Allure 原始數據（不納入版控）
├── allure-report/                    # CI 產生之 Allure HTML 報告（部署至 GitHub Pages）
├── logs/                             # 測試執行的 Log 紀錄檔
├── tests/
│   ├── cases/
│   │   ├── test_purchase_flow.py     # Part 1：正向結帳流程測試
│   │   └── test_negative_cases.py   # Part 2：負向測試
│   ├── pages/                        # Page Object Model 頁面操作層
│   │   ├── base_page.py              # Selenium WebDriver 底層封裝
│   │   ├── home_page.py              # 首頁操作（分類導覽等）
│   │   ├── product_page.py           # 商品頁面操作（加入購物車）
│   │   └── cart_page.py              # 購物車與結帳頁面操作
│   ├── locators/                     # 網頁 UI 元素定位器（依頁面分類）
│   │   ├── home_locators.yaml
│   │   ├── product_locators.yaml
│   │   └── cart_locators.yaml
│   ├── utils/
│   │   ├── data_loader.py            # 讀取 config.yaml 與 locators YAML
│   │   ├── api_client.py             # API 請求工具
│   │   ├── time_utils.py             # 時間格式化工具
│   │   └── file_utils.py             # 檔案操作工具
│   ├── conftest.py                   # Pytest 共用 Fixtures 與 WebDriver 生命週期設定
│   └── config.yaml                   # 專案設定檔（URL、headless 模式等）
├── pyproject.toml                    # 專案元資料與依賴套件定義
├── pytest.ini                        # Pytest 核心行為設定
├── uv.lock                           # uv 鎖定檔（確保所有環境使用相同版本）
├── requirements.txt                  # 備用 Pip 套件清單
├── Justfile                          # 常用指令自動化
├── Readme.md                         # 專案說明文件
├── demo.gif                          # 測試執行展示動畫
├── QA Engineer Assessment_48hrs.pdf  # 評估任務原始說明文件
└── Bug Report.pdf                    # Part 2 負向測試缺陷報告
```
