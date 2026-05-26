import csv
import io
import ssl
import urllib.request

url = "https://data.ntpc.gov.tw/api/datasets/781b822e-214a-4b9a-b4db-32c9f4626d98/csv/file"


def fetch_csv_text(url):
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(url, context=ctx) as response:
            return response.read().decode("utf-8-sig", errors="replace")
    except Exception as first_error:
        print("警告：下載時發生錯誤，嘗試不驗證 SSL 憑證。")
        ctx = ssl._create_unverified_context()
        with urllib.request.urlopen(url, context=ctx) as response:
            return response.read().decode("utf-8-sig", errors="replace")


def pretty_print_csv(text, max_rows=5, max_width=100):
    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    if not rows:
        print("沒有讀到任何資料。")
        return

    fieldnames = reader.fieldnames or []
    print(f"共讀取到 {len(rows)} 筆記錄，欄位數：{len(fieldnames)}")
    print("欄位：", ", ".join(fieldnames))

    for idx, row in enumerate(rows[:max_rows], start=1):
        print(f"\n第 {idx} 筆資料：")
        for field in fieldnames:
            value = (row.get(field) or "").strip()
            if len(value) > max_width:
                value = value[: max_width - 3] + "..."
            print(f"  {field}: {value}")

    if len(rows) > max_rows:
        print(f"\n...已顯示前 {max_rows} 筆資料。")


if __name__ == "__main__":
    try:
        csv_text = fetch_csv_text(url)
        pretty_print_csv(csv_text)
    except Exception as exc:
        print(f"讀取或解析資料時發生錯誤：{exc}")
