from flask import Flask

# Khởi tạo ứng dụng Flask
app = Flask(__name__)


# Định nghĩa trang chủ (Đường dẫn /)
@app.route("/")
def home():
    return "<h1>Chào mừng bạn đến với trang web Flask đầu tiên!</h1>"


if __name__ == "__main__":
    # Chạy server ở cổng 5000, cho phép truy cập từ mọi địa chỉ IP (0.0.0.0) và bật chế độ Debug
    app.run(host="0.0.0.0", port=5000, debug=True)
