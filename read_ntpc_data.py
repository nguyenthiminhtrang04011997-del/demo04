"""
將原本的命令列工具轉為 Flask Web 應用的示例。

提供的路由：
  - `/` : 轉到前端頁面（使用 templates/index.html）
  - `/ntpc/api/data` : 以 JSON 回傳格式化後的 CSV 資料
  - `/ntpc/api/preview` : 同 `/ntpc/api/data`（預覽）
  - `/ntpc/api/health` : 健康檢查

此檔案依賴 `models.py` 中的 `CSVDataFetcher` 與 `DataFormatter`。
"""

import logging
import sys
import urllib.error
from flask import Flask, render_template, jsonify, request
from models import CSVDataFetcher, DataFormatter

app = Flask(__name__)

# 資料來源 URL（與原始程式相同）
NTPC_DATA_URL = "https://data.ntpc.gov.tw/api/datasets/781b822e-214a-4b9a-b4db-32c9f4626d98/csv/file"


@app.route('/')
def index():
    """首頁：使用現有的 templates/index.html 作為前端介面"""
    return render_template('index.html')


@app.route('/ntpc/api/data', methods=['GET'])
def ntpc_get_data():
    """API：下載並回傳格式化的 CSV 資料（JSON）

    Query parameters:
      - max_rows: int (default all rows, 0 表示全部)
      - max_length: int (default 120)
    """
    try:
        max_rows = request.args.get('max_rows', None, type=int)
        max_length = request.args.get('max_length', 120, type=int)

        if max_length < 10 or max_length > 1000:
            return jsonify({"success": False, "error": "max_length 必須在 10-1000 之間"}), 400

        fetcher = CSVDataFetcher(NTPC_DATA_URL)
        data = fetcher.fetch_and_parse()

        if data["total_count"] == 0:
            return jsonify({"success": True, "message": "已成功連接，但未取得資料", "data": None}), 200

        if max_rows is None or max_rows == 0:
            max_rows = data["total_count"]
        elif max_rows < 0 or max_rows > data["total_count"]:
            return jsonify({"success": False, "error": f"max_rows 必須在 0 或 1-{data['total_count']} 之間"}), 400

        formatted = DataFormatter.format_rows_for_display(
            data["rows"], data["fieldnames"], max_rows=max_rows, max_length=max_length
        )
        # 保留總筆數在回應中
        formatted["total_count"] = data["total_count"]

        return jsonify({"success": True, "data": formatted}), 200

    except urllib.error.URLError as e:
        return jsonify({"success": False, "error": f"網路連接錯誤：{str(e)}"}), 503
    except Exception as e:
        return jsonify({"success": False, "error": f"下載或解析資料時發生錯誤：{str(e)}"}), 500


@app.route('/ntpc/api/preview', methods=['GET'])
def ntpc_preview():
    return ntpc_get_data()


@app.route('/ntpc/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "service": "NTPC CSV Data Viewer"}), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({"success": False, "error": "資源不存在"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"success": False, "error": "伺服器內部錯誤"}), 500


if __name__ == '__main__':
    # Configure logging to stdout so terminal shows werkzeug access logs
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(handler)

    werkzeug_logger = logging.getLogger('werkzeug')
    werkzeug_logger.setLevel(logging.INFO)
    werkzeug_logger.addHandler(handler)

    # Run on port 5000 to match desired output
    app.run(host='0.0.0.0', port=5000, debug=True)
