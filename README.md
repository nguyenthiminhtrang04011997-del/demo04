# 新北市開放資料查看器 - Flask 版本

這是一個將原始 Python 爬蟲程式遷移至 Flask Web 框架的完整示例。

## 📋 功能概述

- 🌐 **Web 介面** - 美觀的資料展示頁面
- 🔄 **即時取得** - 從新北市政府開放資料平台下載最新 CSV 資料
- 🔍 **靈活顯示** - 自訂顯示筆數與欄位長度
- ⚠️ **錯誤處理** - 完善的異常捕捉與使用者提示
- 📱 **響應式設計** - 支援手機和平板瀏覽

## 🏗️ 專案架構

```
demo04/
├── app.py                   # Flask 主應用程式（路由層）
├── models.py               # 資料模型層（業務邏輯）
├── requirements.txt        # Python 依賴列表
├── README.md              # 本檔案
└── templates/
    └── index.html         # HTML 前端模板（視圖層）
```

### MVC 架構分說明

- **Model (models.py)**：
  - `CSVDataFetcher` - 負責從 URL 下載與解析 CSV 資料
  - `DataFormatter` - 負責資料格式化與截斷

- **View (templates/index.html)**：
  - 提供使用者介面
  - JavaScript 與 API 互動
  - 實時展示資料

- **Controller (app.py)**：
  - `/` - 首頁路由
  - `/api/data` - 資料 API 端點
  - `/api/preview` - 快速預覽端點
  - `/api/health` - 健康檢查端點

## 🚀 快速開始

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

或直接安裝 Flask：

```bash
pip install Flask==3.0.0
```

### 2. 執行應用

#### 方式一：直接執行

```bash
python app.py
```

#### 方式二：使用 Flask 命令

```bash
# 設定環境變數
set FLASK_APP=app.py
set FLASK_ENV=development

# 執行應用
flask run
```

### 3. 訪問應用

打開瀏覽器，訪問：

```
http://localhost:5000
```

## 📡 API 端點

### GET /
首頁 - 返回 HTML 介面

**範例：**
```
http://localhost:5000/
```

---

### GET /api/data
取得並返回 CSV 資料

**Query 參數：**
- `max_rows` (int, 可選，預設 5) - 最多顯示行數（1-100）
- `max_length` (int, 可選，預設 120) - 欄位最大長度（10-1000）

**範例：**
```
http://localhost:5000/api/data
http://localhost:5000/api/data?max_rows=10&max_length=150
```

**成功回應 (200)：**
```json
{
  "success": true,
  "data": {
    "total_count": 1000,
    "fieldnames": ["欄位1", "欄位2", "欄位3"],
    "field_count": 3,
    "display_count": 5,
    "rows": [
      {"欄位1": "值1", "欄位2": "值2", "欄位3": "值3"},
      ...
    ],
    "has_more": true
  }
}
```

**錯誤回應 (400/500)：**
```json
{
  "success": false,
  "error": "錯誤訊息"
}
```

---

### GET /api/preview
快速預覽資料（使用預設參數）

**範例：**
```
http://localhost:5000/api/preview
```

---

### GET /api/health
健康檢查

**範例：**
```
http://localhost:5000/api/health
```

**回應：**
```json
{
  "status": "healthy",
  "service": "NTPC CSV Data Viewer"
}
```

## 🔧 配置

在 `app.py` 中可以修改以下配置：

```python
# 資料來源 URL
NTPC_DATA_URL = "https://data.ntpc.gov.tw/api/datasets/..."

# Flask 應用配置
app.run(
    host='0.0.0.0',      # 監聽所有介面
    port=5000,           # 埠口號
    debug=True           # 開發環境開啟調試
)
```

## ✨ 特色功能

### 1. SSL 驗證容錯
- 首先嘗試正常 HTTPS 連接
- 若 SSL 驗證失敗，自動降級至無驗證方式

### 2. 優雅的錯誤處理
- 網路錯誤 → 返回 503 Service Unavailable
- 參數驗證失敗 → 返回 400 Bad Request
- 伺服器錯誤 → 返回 500 Internal Server Error
- 資源不存在 → 返回 404 Not Found

### 3. 資料格式化
- 自動截斷過長字符串（保留 "..." 省略號）
- CSV DictReader 方式解析，易於擴展

### 4. 前端互動
- 實時加載動畫
- 成功/錯誤提示
- 表格數據展示
- 響應式佈局

## 🛠️ 開發與除錯

### 啟用詳細日誌

編輯 `app.py`，設置：

```python
if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,        # 自動重載
        use_reloader=True  # 檔案變化時重啟
    )
```

### 測試 API

使用 curl：

```bash
# 基本請求
curl http://localhost:5000/api/data

# 帶參數請求
curl "http://localhost:5000/api/data?max_rows=10&max_length=200"

# 健康檢查
curl http://localhost:5000/api/health
```

使用 Python requests：

```python
import requests

response = requests.get('http://localhost:5000/api/data', 
                       params={'max_rows': 10, 'max_length': 150})
data = response.json()
print(data)
```

## 📊 原始程式 vs Flask 版本對比

### 原始程式架構
```
read_kcg_data.py / read_ntpc_data.py
├── 資料獲取邏輯
├── CSV 解析邏輯
├── 顯示邏輯
└── 主程式
```

**限制：**
- 只能在命令列執行
- 每次需重新下載資料
- 無法提供 Web 介面
- 耦合度高，難以維護

### Flask 版本架構
```
models.py          # 可重用的業務邏輯
├── CSVDataFetcher
└── DataFormatter

app.py            # 路由與 API
├── 首頁路由
├── 資料 API
├── 預覽 API
└── 健康檢查

templates/        # 前端視圖
└── index.html
```

**改善：**
- ✅ 提供 Web 介面
- ✅ RESTful API 設計
- ✅ MVC 架構，高內聚低耦合
- ✅ 完善的錯誤處理
- ✅ 易於擴展（如加入緩存、數據庫等）
- ✅ 支援多用戶並發訪問

## 🔐 生產環境建議

1. **關閉 Debug 模式**
   ```python
   app.run(debug=False)
   ```

2. **使用生產級 WSGI 伺服器**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

3. **加入環境變數配置**
   ```python
   import os
   DEBUG = os.getenv('DEBUG', 'False') == 'True'
   ```

4. **加入數據緩存**
   ```python
   from functools import lru_cache
   # 緩存資料 5 分鐘
   ```

5. **使用 HTTPS**
   ```python
   app.run(ssl_context='adhoc')
   ```

## 📚 相關資源

- [Flask 官方文檔](https://flask.palletsprojects.com/)
- [新北市政府開放資料平台](https://data.ntpc.gov.tw/)
- [RESTful API 設計指南](https://restfulapi.net/)

## 📝 許可證

MIT License

---

**原始程式作者:** N/A  
**Flask 遷移版本:** 2024  
**最後更新:** 2024-05-26
