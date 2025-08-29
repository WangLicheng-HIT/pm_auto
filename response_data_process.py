import json
from datetime import datetime
import pytz  # 处理时区转换，需安装：pip install pytz

def data_process_polymarket(json_data):

    try:
        # 1. 解析带转义字符的JSON字符串
        # 注意：这里的JSON字符串中，outcomes和outcomePrices等字段的值本身也是JSON字符串，需要二次解析
        data_list = json.loads(json_data)
        market_data = data_list[0]  # 取第一个元素

        # 2. 处理嵌套的JSON字符串字段（outcomes和outcomePrices是字符串形式的数组）
        outcomes = json.loads(market_data["outcomes"])
        outcome_prices = json.loads(market_data["outcomePrices"])

        # 3. 提取Up和Down价格
        up_price = float(outcome_prices[0])
        down_price = float(outcome_prices[1])

        # 4. 获取当前北京时间
        beijing_tz = pytz.timezone('Asia/Shanghai')
        current_time = datetime.now(beijing_tz).strftime("%Y-%m-%d %H:%M:%S %Z%z")

        # 5. 提取其他关键信息
        last_trade_price = market_data.get("lastTradePrice")
        best_bid = market_data.get("bestBid")
        best_ask = market_data.get("bestAsk")
        volume_24hr = market_data.get("volume24hr")

        # # 6. 打印结果
        # print("===== 解析结果 =====")
        # print(f"Up价格: {up_price} ({up_price * 100:.2f}%)")
        # print(f"Down价格: {down_price} ({down_price * 100:.2f}%)")
        # print(f"当前北京时间: {current_time}")
        # print(f"最后交易价格: {last_trade_price}")
        # print(f"最佳买入价: {best_bid}")
        # print(f"最佳卖出价: {best_ask}")
        # print(f"24小时成交量: {volume_24hr}")
        return up_price, down_price

    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {e}")
    except Exception as e:
        print(f"处理过程中出错: {e}")


def data_process_price(json_data):
    try:
        # 1. 解析带转义字符的JSON字符串
        data_list = json.loads(json_data)
        return data_list['openPrice'], data_list['closePrice']
    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {e}")
    except Exception as e:
        print(f"处理过程中出错: {e}")