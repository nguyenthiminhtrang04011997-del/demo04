"""
Flask 應用程式主檔 - 路由與業務邏輯整合
"""
import urllib.error
from flask import Flask, render_template, jsonify, request
from models import CSVDataFetcher, DataFormatter

app = Flask(__name__)

# 新北市政府開放資料 URL
NTPC_DATA_URL = "https://data.ntpc.gov.tw/api/datasets/781b822e-214a-4b9a-b4db-32c9f4626d98/csv/file"


@app.route('/')
def index():
    """首頁 - 顯示資料查看器"""
    return render_template('index.html')


@app.route('/api/data', methods=['GET'])
def get_data():
    """
    API 端點 - 獲取並返回 CSV 資料
    
    Query Parameters:
        max_rows (int): 最多顯示行數；預設全部資料，0 表示全部
        max_length (int): 欄位最大長度，預設 120
        
    Returns:
        JSON: 格式化後的資料，或錯誤訊息
    """
    try:
        max_rows = request.args.get('max_rows', None, type=int)
        max_length = request.args.get('max_length', 120, type=int)
        
        if max_length < 10 or max_length > 1000:
            return jsonify({
                "success": False,
                "error": "max_length 必須在 10-1000 之間"
            }), 400
        
        # 獲取並解析資料
        fetcher = CSVDataFetcher(NTPC_DATA_URL)
        data = fetcher.fetch_and_parse()
        
        if data["total_count"] == 0:
            return jsonify({
                "success": True,
                "message": "已成功連接，但未取得資料",
                "data": None
            }), 200

        if max_rows is None or max_rows == 0:
            max_rows = data["total_count"]
        elif max_rows < 0 or max_rows > data["total_count"]:
            return jsonify({
                "success": False,
                "error": f"max_rows 必須在 0 或 1-{data['total_count']} 之間"
            }), 400
        
        # 格式化資料
        formatter = DataFormatter()
        formatted_data = formatter.format_rows_for_display(
            data["rows"],
            data["fieldnames"],
            max_rows=max_rows,
            max_length=max_length
        )
        
        return jsonify({
            "success": True,
            "data": formatted_data
        }), 200
        
    except urllib.error.URLError as e:
        return jsonify({
            "success": False,
            "error": f"網路連接錯誤：{str(e)}"
        }), 503
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"下載或解析資料時發生錯誤：{str(e)}"
        }), 500


@app.route('/api/preview', methods=['GET'])
def preview_data():
    """
    API 端點 - 快速預覽資料（預設參數）
    
    Returns:
        JSON: 前 5 筆資料的格式化展示
    """
    return get_data()


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康檢查端點"""
    return jsonify({
        "status": "healthy",
        "service": "NTPC CSV Data Viewer"
    }), 200


@app.errorhandler(404)
def not_found(error):
    """404 錯誤處理"""
    return jsonify({
        "success": False,
        "error": "資源不存在"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """500 錯誤處理"""
    return jsonify({
        "success": False,
        "error": "伺服器內部錯誤"
    }), 500


if __name__ == '__main__':
    # 開發環境設定
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
