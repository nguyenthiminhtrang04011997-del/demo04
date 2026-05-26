import csv
import io
import ssl
import urllib.request

url = "https://data.ntpc.gov.tw/api/datasets/781b822e-214a-4b9a-b4db-32c9f4626d98/csv/file"


def fetch_url(url):
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(url, context=ctx) as response:
            return response.read()
    except Exception as first_error:
        if "CERTIFICATE_VERIFY_FAILED" in str(first_error):
            print("警告：SSL 憑證驗證失敗，改為不驗證方式下載資料。")
            ctx = ssl._create_unverified_context()
            with urllib.request.urlopen(url, context=ctx) as response:
                return response.read()
        raise


def pretty_print_rows(rows, fieldnames, max_rows=5, max_length=120):
    print(f"共讀取 {len(rows)} 筆資料，欄位數：{len(fieldnames)}")
    print("欄位名稱：", ", ".join(fieldnames))

    for index, row in enumerate(rows[:max_rows], start=1):
        print(f"\n第 {index} 筆資料：")
        for field in fieldnames:
            value = (row.get(field) or "").strip()
            if len(value) > max_length:
                value = value[: max_length - 3] + "..."
            print(f"  {field}: {value}")

    if len(rows) > max_rows:
        print(f"\n...已顯示前 {max_rows} 筆資料。")


if __name__ == "__main__":
    try:
        data = fetch_url(url)
        text = data.decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)

        if not rows:
            print("已成功下載，但沒有讀到任何資料。")
        else:
            pretty_print_rows(rows, reader.fieldnames)
    except Exception as e:
        print(f"下載或解析資料時發生錯誤: {e}")
