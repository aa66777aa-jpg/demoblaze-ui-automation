# DemoBlaze Web UI Automation Testing

這是針對 [DemoBlaze](https://www.demoblaze.com/) 網站撰寫的 Web UI 自動化測試專案，採用 **Page Object Model (POM)** 架構，涵蓋正向結帳流程（含訂單 `Id` 與 `Amount` 擷取驗證）與參數化負向表單驗證測試，並整合 **Allure Report** 與 **GitHub Actions CI/CD** 自動發布線上測試報告。

![demo](demo.gif)

---

## ⚡ Quick Start

```bash
# 1. 安裝依賴套件（含 dev 工具 ruff）
uv sync

# 2. 執行所有測試（預設 headless 模式）
just test

# 3. 開啟 Allure 測試報告
just report
```

> 想在本機觀看瀏覽器實際操作畫面？直接執行 `just test-headed`（或設定環境變數 `HEADLESS=false`），無須修改 `tests/config.yaml`。

---

## ⚙️ 環境與前置需求 (Prerequisites)

在執行此專案之前，請確保您的開發環境已安裝以下軟體：

- **Python 3.10+**
- **Google Chrome** 瀏覽器（由 Selenium Manager 自動管理對應的 ChromeDriver）
- **uv**（管理 Python 虛擬環境與鎖定套件版本）
- **Allure Commandline**（於本機產生並檢視測試報告時使用）
- **just**（常用指令任務執行器）

### 安裝 uv

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 安裝 Allure CLI

```bash
# 跨平台（透過 Node.js / npm 安裝 Allure 3）
npm install -g allure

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

# Windows (Scoop / winget)
scoop install just
winget install --id Casey.Just
```

> 詳細安裝說明請參考 [just 官方文件](https://github.com/casey/just#installation)。

---

## 📦 依賴套件 (Dependencies)

套件與工具版本統一定義於 `pyproject.toml` 並由 `uv.lock` 鎖定：

| 套件 | 版本 | 用途 |
|------|------|------|
| `selenium` | 4.41.0 | Web 瀏覽器自動化操作與 Explicit Wait |
| `pytest` | 9.0.2 | 核心測試框架與參數化 / Fixture 管理 |
| `allure-pytest` | 2.15.3 | 步驟追蹤、截圖附加與 Allure 報告資料產出 |
| `requests` | 2.32.5 | 前置連線健康檢查（確認目標站台 HTTP 200） |
| `PyYAML` | 6.0.3 | 讀取 `config.yaml` 與各頁面 XPath 定位器 |
| `ruff` *(dev)* | 0.17.7 | 程式碼靜態檢查（Linter）與自動格式化 |

```bash
uv sync
```

> **備用方式**：若未安裝 `uv`，亦可使用 `pip install -r requirements.txt` 安裝執行期套件，但建議優先使用 `uv sync` 確保環境完全一致。

---

## 🚀 如何執行測試 (How to Run Tests)

```bash
# 執行全部測試（headless）
just test
# 或直接呼叫 pytest
uv run python -m pytest

# 以視窗模式執行（本機除錯觀察畫面）
just test-headed
# 或透過環境變數覆寫
HEADLESS=false uv run python -m pytest

# 僅執行單一測試檔案
just test tests/cases/test_purchase_flow.py
```

### Justfile 常用指令

| 指令 | 說明 |
|------|------|
| `just help` | 顯示所有可用指令清單 |
| `just test [ARGS]` | 執行測試（可附加任意 pytest 參數） |
| `just test-headed [ARGS]` | 以有頭視窗模式執行測試 |
| `just lint` | 執行 `ruff check --fix`、`ruff format` 與 `ruff clean` |
| `just lint-check` | 僅檢查程式碼規範與排版而不修改檔案（CI 使用） |
| `just report` | 以本機瀏覽器啟動並檢視 Allure 報告 |
| `just update` | 更新 `uv` 工具本身 |
| `just all` | 依序執行 `update` → `lint` → `test` → `report` |

---

## 📊 Allure 測試報告與可觀測性 (Allure Report & Observability)

本專案針對測試可觀測性做了完整整合：

- **步驟樹追蹤（`@allure.step`）**：Page Object 每個操作步驟與參數自動展開於 Allure 報告中。
- **自動截圖與證據留存**：結帳完成自動截圖並附加解析後的 `Id` 與 `Amount`；若測試發生非預期失敗或命中已知缺陷（`xfail`），`conftest.py` 的 Hook 會自動處理殘留 Alert 並擷取畫面與當前網址附上報告。
- **環境與執行器資訊**：測試結束自動寫入 `environment.properties`（OS、Python、Selenium、Headless 狀態），CI 亦會寫入 `executor.json` 連結回 GitHub Actions Run。

### ☁️ GitHub Actions（CI/CD 環境）

- **線上最新報告**：https://aa66777aa-jpg.github.io/MetAI-Interview/

CI 工作流程（`.github/workflows/main.yml`）於 **`ubuntu-latest`** 執行：

1. 安裝 `uv`、Google Chrome 並以 `uv sync --locked` 同步鎖定依賴
2. 執行 **Ruff Lint & Format Check** 確保程式碼品質
3. 透過 `GITHUB_TOKEN` 認證安裝最新版 Allure CLI（避免匿名 API Rate Limit）
4. 執行完整 UI 自動化測試套件（已知缺陷以 `xfail(strict=True)` 管理，確保真實回歸錯誤能正確觸發紅燈守門）
5. **無論測試通過或失敗（`if: always()`）皆會產生 Allure HTML 報告**，上傳 Workflow Artifact，並於推送至 `main` 分支時自動部署至 GitHub Pages

---

## 🧪 測試案例清單 (Test Scenarios)

### Part 1：正向結帳流程 — `tests/cases/test_purchase_flow.py`

- 前置健康檢查確認 DemoBlaze 網站可正常連線（HTTP 200）
- 進入首頁切換至 `Laptops` 分類（透過 DOM `staleness` 同步等待 AJAX 列表刷新，零 `time.sleep`）
- 選擇 `"Sony vaio i5"` 加入購物車，並讀取、關閉原生 Browser Alert
- 進入 `Cart` 頁面開啟 `Place Order`，填寫購買人 `Name` 與 `Credit Card` 後送出
- 驗證 `"Thank you for your purchase!"` 成功訊息，並以正規表示式獨立擷取訂單 **`Id`** 與 **`Amount`**（比對預期金額 `790 USD`），輸出至 Console Log 與 Allure 報告附件

### Part 2：負向測試（參數化必填欄位驗證）— `tests/cases/test_negative_cases.py`

以 `@pytest.mark.parametrize` 涵蓋三種必填欄位缺漏組合：
1. `Name` 與 `Credit Card` 皆未填寫
2. 僅填寫 `Name`、未填寫 `Credit Card`
3. 未填寫 `Name`、僅填寫 `Credit Card`

- 驗證系統是否符合模擬 UX 規格（應於輸入框下方顯示紅色錯誤文字，不應彈出原生 Browser Alert）。
- 因 DemoBlaze 目前確實存在彈出原生 Alert 的行為，測試以 `@pytest.mark.xfail(strict=True)` 標註關聯至 `BUG-001`；一旦未來前端修復，測試會自動以 `XPASS` 提醒團隊更新。

---

## 🐛 Part 2 缺陷報告摘要 (Bug Report — `BUG-001`)

> 完整排版含視覺截圖證據版本請見 Repo 根目錄的 **[`Bug Report.pdf`](Bug%20Report.pdf)**。

- **Title**: `[UI/UX] Checkout form uses browser alert instead of inline red error messages`
- **Severity**: **Minor**（阻擋空表單送出的功能有效，但錯誤呈現違反 UI/UX 規範並阻塞頁面操作）
- **Priority**: **Medium**（結帳屬核心轉換路徑，建議於下個 Sprint 修正以維持體驗一致性）
- **Pre-conditions**:
  1. 購物車內已加入至少一項商品（如 `Sony vaio i5`）。
  2. 進入 `Cart` 頁面並點擊 `Place Order` 開啟結帳表單彈窗。
- **Steps to Reproduce**:
  1. 保持必填欄位缺漏（`Name` 與 `Credit Card` 皆空、僅填 `Name`、或僅填 `Credit Card`）。
  2. 點擊結帳彈窗右下角的 `Purchase` 按鈕。
  3. 觀察系統錯誤提示呈現方式。
- **Expected Result vs. Actual Result**:
  - **Expected**: 不應彈出瀏覽器原生 `window.alert()`；未填寫的必填欄位下方應直接以紅色文字顯示錯誤提示。
  - **Actual**: 系統跳出原生 Browser Alert 彈窗，固定顯示 `"Please fill out Name and Creditcard."`（亦未區分具體缺漏欄位）。
- **Improvement Suggestion**:
  1. 移除前端提交事件中的 `alert()` 呼叫。
  2. 於 `#name` 與 `#card` 欄位下方加入 inline 錯誤容器（如 `<small class="invalid-feedback text-danger">`），依實際缺漏欄位顯示對應紅字與紅色邊框（`is-invalid` / `aria-invalid="true"`）。
  3. 監聽欄位 `input` 事件，於使用者補填內容時即時清除錯誤狀態。

---

## 📁 專案架構 (Project Structure)

```text
MetAI-Interview/
├── .github/
│   └── workflows/
│       └── main.yml                  # GitHub Actions CI/CD（Lint + Test + Allure Pages 部署）
├── tests/
│   ├── cases/
│   │   ├── test_purchase_flow.py     # Part 1：正向結帳流程與訂單 Id/Amount 擷取驗證
│   │   └── test_negative_cases.py    # Part 2：參數化負向必填欄位驗證（xfail BUG-001）
│   ├── pages/                        # Page Object Model 頁面操作層
│   │   ├── base_page.py              # Web 類別：Selenium Explicit Wait 底層封裝（零 sleep）
│   │   ├── home_page.py              # 首頁導覽與分類 AJAX 切換同步
│   │   ├── product_page.py           # 商品選取與加入購物車 Alert 處理
│   │   └── cart_page.py              # 購物車結帳、訂單解析與 Alert 檢查
│   ├── locators/                     # 依頁面拆分的 XPath 定位器（YAML）
│   │   ├── home_locators.yaml
│   │   ├── product_locators.yaml
│   │   └── cart_locators.yaml
│   ├── utils/
│   │   ├── data_loader.py            # 快取讀取 config.yaml 與 locators YAML
│   │   ├── api_client.py             # HTTP 連線狀態檢查工具
│   │   └── time_utils.py             # 時間戳記格式化工具
│   ├── conftest.py                   # Pytest Fixtures、--headed 參數、失敗自動截圖與環境資訊 Hook
│   └── config.yaml                   # 預設執行設定與測試資料
├── pyproject.toml                    # 專案依賴、Pytest 設定與 Ruff 規則定義
├── uv.lock                           # uv 套件版本鎖定檔
├── requirements.txt                  # 備用 Pip 執行期套件清單
├── Justfile                          # 常用開發與測試自動化指令
├── AGENTS.md                         # AI Coding Agent 專案規範與維護指引
├── Readme.md                         # 專案說明文件（含 Bug Report 摘要）
├── Bug Report.pdf                    # Part 2 負向測試缺陷報告（含截圖證據）
├── QA Engineer Assessment_48hrs.pdf  # 技術測評原始題目說明
└── demo.gif                          # 測試執行展示動畫
```
