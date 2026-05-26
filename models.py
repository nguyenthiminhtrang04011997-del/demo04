"""
資料模型層 - 處理資料獲取與解析邏輯
"""
import csv
import io
import ssl
import urllib.request


class CSVDataFetcher:
    """CSV 資料獲取器"""
    
    def __init__(self, url):
        self.url = url
    
    def fetch_data(self):
        """
        從指定 URL 下載 CSV 資料
        
        Returns:
            str: CSV 文本內容
            
        Raises:
            Exception: 下載失敗時拋出異常
        """
        ctx = ssl.create_default_context()
        try:
            with urllib.request.urlopen(self.url, context=ctx) as response:
                return response.read().decode("utf-8-sig", errors="replace")
        except Exception as first_error:
            if "CERTIFICATE_VERIFY_FAILED" in str(first_error):
                # SSL 驗證失敗，改用未驗證方式
                ctx = ssl._create_unverified_context()
                with urllib.request.urlopen(self.url, context=ctx) as response:
                    return response.read().decode("utf-8-sig", errors="replace")
            raise
    
    def parse_csv(self, csv_text):
        """
        解析 CSV 文本
        
        Args:
            csv_text (str): CSV 文本內容
            
        Returns:
            tuple: (fieldnames, rows) - 欄位名稱與資料列表
        """
        reader = csv.DictReader(io.StringIO(csv_text))
        rows = list(reader)
        fieldnames = reader.fieldnames or []
        return fieldnames, rows
    
    def fetch_and_parse(self):
        """
        下載並解析資料（一次性操作）
        
        Returns:
            dict: 包含 fieldnames、rows、total_count 的字典
            
        Raises:
            Exception: 操作失敗時拋出異常
        """
        csv_text = self.fetch_data()
        fieldnames, rows = self.parse_csv(csv_text)
        return {
            "fieldnames": fieldnames,
            "rows": rows,
            "total_count": len(rows)
        }


class DataFormatter:
    """資料格式化工具"""
    
    @staticmethod
    def truncate_value(value, max_length=120):
        """截斷過長的字符串"""
        if not value:
            return ""
        value_str = str(value).strip()
        if len(value_str) > max_length:
            return value_str[:max_length - 3] + "..."
        return value_str
    
    @staticmethod
    def format_rows_for_display(rows, fieldnames, max_rows=None, max_length=120):
        """
        格式化資料用於前端展示
        
        Args:
            rows (list): CSV 資料列表
            fieldnames (list): 欄位名稱
            max_rows (int|None): 最多顯示行數；None 表示顯示全部
            max_length (int): 每個欄位最大長度
            
        Returns:
            dict: 包含格式化後的資料
        """
        if max_rows is None:
            max_rows = len(rows)

        display_rows = []
        for row in rows[:max_rows]:
            formatted_row = {}
            for field in fieldnames:
                value = row.get(field) or ""
                formatted_row[field] = DataFormatter.truncate_value(value, max_length)
            display_rows.append(formatted_row)
        
        return {
            "total_count": len(rows),
            "fieldnames": fieldnames,
            "field_count": len(fieldnames),
            "display_count": min(len(rows), max_rows),
            "rows": display_rows,
            "has_more": len(rows) > max_rows
        }
