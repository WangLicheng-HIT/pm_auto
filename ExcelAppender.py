import pandas as pd
import datetime
import os

class ExcelAppender:
    def __init__(self, base_name="crypto_records", sheet_name="Sheet1"):
        """初始化时创建当日的文件（仅精确到日期）"""
        self.base_name = base_name
        self.sheet_name = sheet_name
        self.columns = ["记录时间", "币种", "0点价格", "当前价格", "up价格", "down价格", "涨跌幅", "川普值"]

        # 创建文件夹
        self._update_folder()

        # 更新文件名（每天一个文件）
        self._update_file_name()

        # 文件位置
        self._update_file_path()

        # 首次运行或文件不存在时创建新文件
        if not os.path.exists(self.file_path):
            self._create_new_file()

    def _update_folder(self):
        """确保基础文件夹存在，不存在则创建"""
        if not os.path.exists(self.base_name):
            os.makedirs(self.base_name)
            print(f"已创建基础文件夹: {self.base_name}")
        else:
            print(f"基础文件夹已存在: {self.base_name}")

    def _update_file_name(self):
        """根据当前日期生成文件名（格式：基础名_YYYYMMDD.xlsx）"""
        today = datetime.datetime.now().strftime("%Y%m%d")
        self.file_name = f"{self.base_name}_{today}.xlsx"
        return self.file_name

    def _update_file_path(self):
        """根据当前日期生成文件路径"""
        self.file_path = os.path.join(self.base_name, self.file_name)
        return self.file_path

    def _create_new_file(self):
        """创建新文件并写入表头"""
        df = pd.DataFrame(columns=self.columns)
        with pd.ExcelWriter(self.file_path, engine="openpyxl", mode="w") as writer:
            df.to_excel(writer, sheet_name=self.sheet_name, index=False)
        print(f"已创建当日文件: {self.file_path}")

    def append_data(self, data):
        """追加数据到当日文件，跨天时自动创建新文件"""
        # 检查是否跨天，如果跨天则更新文件名并创建新文件
        current_file = self._update_file_name()
        current_file_path = self._update_file_path()
        if not os.path.exists(current_file_path):
            self._create_new_file()

        # 读取现有数据并拼接新数据
        existing_df = pd.read_excel(self.file_path, sheet_name=self.sheet_name)
        new_df = pd.DataFrame(data, columns=self.columns)
        combined_df = pd.concat([existing_df, new_df], ignore_index=True)

        # 写入文件
        with pd.ExcelWriter(self.file_path, engine="openpyxl", mode="w") as writer:
            combined_df.to_excel(writer, sheet_name=self.sheet_name, index=False)

        print(f"已追加 {len(data)} 行数据到: {self.file_path}")
        return combined_df