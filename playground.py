import pandas as pd
import datetime
import os


def append_to_excel(data, file_name="data_records.xlsx", sheet_name="Sheet1"):
    """
    将五列数据追加到Excel表格

    参数:
        data: 包含五列数据的列表，格式为 [[col1, col2, col3, col4, col5], ...]
        file_name: Excel文件名
        sheet_name: 工作表名称
    """
    # 检查数据格式是否正确（确保每行都是五列）
    for row in data:
        if len(row) != 5:
            raise ValueError("每条数据必须包含五列")

    # 创建DataFrame，指定五列的列名（可根据实际需求修改）
    df = pd.DataFrame(data, columns=["时间", "币种", "当前价格", "12:00价格", "涨跌幅"])

    # 检查文件是否存在
    if os.path.exists(file_name):
        # 读取已有数据
        existing_df = pd.read_excel(file_name, sheet_name=sheet_name)
        # 拼接新数据（忽略原有索引，重新生成）
        combined_df = pd.concat([existing_df, df], ignore_index=True)
    else:
        # 如果文件不存在，直接使用新数据
        combined_df = df

    # 保存到Excel（使用openpyxl引擎支持.xlsx格式）
    with pd.ExcelWriter(file_name, engine="openpyxl", mode="w") as writer:
        combined_df.to_excel(writer, sheet_name=sheet_name, index=False)

    print(f"已成功追加 {len(data)} 行数据到 {file_name}")
    return combined_df


# 示例用法
if __name__ == "__main__":
    # 示例：生成五列测试数据（时间、币种、当前价格、12:00价格、涨跌幅）
    test_data = [
        [datetime.datetime.now(), "BTC", 118849.97, 118000.50, "+0.72%"],
        [datetime.datetime.now(), "ETH", 4216.0, 4190.25, "+0.61%"],
        [datetime.datetime.now(), "SOL", 181.38, 180.10, "+0.71%"]
    ]

    # 追加数据到Excel
    result_df = append_to_excel(test_data)

    # 打印当前表格内容
    print("\n当前表格内容：")
    print(result_df)
