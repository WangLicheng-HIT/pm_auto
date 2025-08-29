import requests
from datetime import datetime, timedelta
from response_data_process import data_process_polymarket, data_process_price
from ExcelAppender import ExcelAppender
import sched
import time
import pytz

# 获取指定的数字货币信息：bitcoin or ethereum, 缩写为 BTC or ETH
def coincurrent_data_request(name:str, name_abbreviation_upper:str):

    # url = "https://polymarket.com/_next/data/702EG_hxuE8OjLTsK2RnW/event/bitcoin-up-or-down-on-august-11.json?slug=bitcoin-up-or-down-on-august-11"
    # 默认使用今天和明天（如果未提供日期）
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    today = datetime.now().strftime("%Y-%m-%d")

    # 处理默认日期
    event_date = yesterday
    end_date = today

    # 构造带时区的完整时间字符串 (UTC时间 16:00 对应北京时间 00:00)
    event_start_time = f"{event_date}T16:00:00Z"
    end_time = datetime.now(pytz.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')

    # 关键：将日期转换为「英文月份-数字日」格式（如 august-11）
    try:
        # 字符串转datetime（格式：YYYY-MM-DD）
        end_date_obj = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        print(f"日期格式错误！请使用 'YYYY-MM-DD' 格式，当前输入: {end_date}")

    # 生成英文月份-日格式（如 august-11）
    month_name = end_date_obj.strftime("%B").lower()  # 英文月份（小写）
    day = end_date_obj.strftime("%d").lstrip('0')  # 去除日的前导零（如 05→5）

    url_poly = f"https://gamma-api.polymarket.com/markets?slug={name}-up-or-down-on-{month_name}-{day}"
    url_price = f"https://polymarket.com/api/crypto/crypto-price?symbol={name_abbreviation_upper}&eventStartTime={event_start_time}&variant=daily&endDate={end_time}" #"https://closingbet.xyz/"

    # 获取polymarket价格
    try:
        # 发送 polymarket GET 请求
        proxies = {
            "http": "http://127.0.0.1:7890",  # 替换为你的代理
            "https": "http://127.0.0.1:7890"
        }
        response_polymarket = requests.get(url_poly, proxies=proxies) #headers=headers

        # 原始二进制数据（替换为你的数据）
        # # 第一步：使用Brotli解压缩
        # decompressed_data = brotli.decompress(binary_data)
        # print("Brotli解压缩成功，解压后长度：", len(decompressed_data))

        # 对数据进行处理
        up, down = data_process_polymarket(response_polymarket.content)


        # # 打印响应状态码
        # print(f"响应状态码: {response.status_code}")
        #
        # # 打印响应内容
        # print("\n响应内容:")
        # print(response.text)

    except requests.exceptions.RequestException as e:
        print(f"polymarket请求发生错误: {e}")

    # 获取当前数字货币当前价格
    try:
        # 发送 polymarket GET 请求
        proxies = {
            "http": "http://127.0.0.1:7890",  # 替换为你的代理
            "https": "http://127.0.0.1:7890"
        }
        response_price = requests.get(url_price, proxies=proxies) #headers=headers
        openPrice, currentPrice = data_process_price(response_price.content.decode('utf-8'))

    except requests.exceptions.RequestException as e:
        print(f"price请求发生错误: {e}")

    # 返回 up and down 价格，以及开盘和当前价
    return up, down, openPrice, currentPrice

# 川普值计算
def calculate_trump_num(upPrice, downPrice, openPrice, currentPrice):
    if upPrice > 0.5:
        up_percent = (currentPrice - openPrice)/openPrice
        return up_percent, 100 * (upPrice - 0.5) / up_percent
    else:
        down_percent = (currentPrice - openPrice) / openPrice
        return down_percent, 100 * (0.5 - downPrice) / down_percent

# 每半个小时采集一次
def job(sc):
    """要运行的任务，运行后重新调度下一次"""
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"任务运行中... 当前时间: {current_time}")

    # 在这里添加你的业务逻辑
    BTC_up, BTC_down, BTC_openPrice, BTC_currentPrice = coincurrent_data_request('bitcoin', 'BTC')
    ETH_up, ETH_down, ETH_openPrice, ETH_currentPrice = coincurrent_data_request('ethereum', 'ETH')

    # 计算川普值
    change_percent_BTC, trump_num_BTC = calculate_trump_num(BTC_up, BTC_down, BTC_openPrice, BTC_currentPrice)
    change_percent_ETH, trump_num_ETH = calculate_trump_num(ETH_up, ETH_down, ETH_openPrice, ETH_currentPrice)

    # 保存到excel表格
    bitcoin_data = [current_time, 'bitcoin', BTC_openPrice, BTC_currentPrice, BTC_up, BTC_down, change_percent_BTC, trump_num_BTC]
    ethereum_data = [current_time, 'ethereum', ETH_openPrice, ETH_currentPrice, ETH_up, ETH_down, change_percent_ETH, trump_num_ETH]

    excel_appender_BTC.append_data(bitcoin_data)
    excel_appender_ETH.append_data(ethereum_data)

    # 计算下一次运行时间（30分钟后）
    next_run = time.time() + 30 * 60  # 30分钟 = 1800秒
    sc.enterabs(next_run, 1, job, (sc,))


def run_minutely_task():
    """每分钟    每分钟运行一次，确保运行时间为每个整点或每过1分钟的时间点
    例如: 09:00, 09:01, 09:02...依次类推
    """

    def calculate_first_run_time():
        """计算最近的整分时间点（当前分钟的0秒）"""
        now = datetime.now()
        # 下一个整分点（当前分钟的0秒，若当前秒数为0则立即运行）
        return now.replace(second=0, microsecond=0) + timedelta(minutes=1)

    def job(sc):
        """每分钟执行的任务"""
        now = time.time()
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"任务运行中 → {current_time}")

        # 在这里添加你的业务逻辑
        BTC_up, BTC_down, BTC_openPrice, BTC_currentPrice = coincurrent_data_request('bitcoin', 'BTC')
        ETH_up, ETH_down, ETH_openPrice, ETH_currentPrice = coincurrent_data_request('ethereum', 'ETH')

        # 计算川普值
        change_percent_BTC, trump_num_BTC = calculate_trump_num(BTC_up, BTC_down, BTC_openPrice, BTC_currentPrice)
        change_percent_ETH, trump_num_ETH = calculate_trump_num(ETH_up, ETH_down, ETH_openPrice, ETH_currentPrice)

        # 保存到excel表格
        bitcoin_data = [[current_time, 'bitcoin', BTC_openPrice, BTC_currentPrice, BTC_up, BTC_down, change_percent_BTC,
                        trump_num_BTC]]
        ethereum_data = [[current_time, 'ethereum', ETH_openPrice, ETH_currentPrice, ETH_up, ETH_down,
                         change_percent_ETH, trump_num_ETH]]

        excel_appender_BTC.append_data(bitcoin_data)
        excel_appender_ETH.append_data(ethereum_data)


        # 计算下一次运行时间（当前时间 + 1分钟）
        next_run = now + 60  # 60秒 = 1分钟
        sc.enterabs(next_run, 1, job, (sc,))
        print(f"下次运行时间: {datetime.fromtimestamp(next_run).strftime('%H:%M:%S')}\n")

        # 初始化调度器

    scheduler = sched.scheduler(time.time, time.sleep)

    # 计算首次运行时间（最近的整分点）
    first_run = calculate_first_run_time()
    print(f"首次运行时间: {first_run.strftime('%Y-%m-%d %H:%M:%S')}")
    print("运行间隔: 1分钟（按Ctrl+C停止）\n")

    # 安排首次运行
    scheduler.enterabs(first_run.timestamp(), 1, job, (scheduler,))

    try:
        scheduler.run()
    except KeyboardInterrupt:
        print("程序已手动停止")




if __name__ == "__main__":
    # 初始化Excel追加器（程序启动时创建新文件）
    excel_appender_BTC = ExcelAppender('btc_data')
    excel_appender_ETH = ExcelAppender('eth_data')
    run_minutely_task()
    # # 初始化调度器
    # scheduler = sched.scheduler(time.time, time.sleep)
    #
    # # 初始化Excel追加器（程序启动时创建新文件）
    # excel_appender_BTC = ExcelAppender('btc_data')
    # excel_appender_ETH = ExcelAppender('eth_data')
    #
    # # 计算首次运行时间（最近的整点半）
    # now = datetime.datetime.now()
    # # 如果当前分钟 < 30，首次运行在当前小时的30分；否则在下一小时的30分
    # if now.minute < 30:
    #     first_run = now.replace(minute=30, second=0, microsecond=0)
    # else:
    #     first_run = (now + datetime.timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    #
    # # 转换为时间戳
    # first_run_timestamp = first_run.timestamp()
    #
    # print(f"首次运行时间: {first_run.strftime('%Y-%m-%d %H:%M:%S')}")
    # print("调度器已启动...")
    #
    # # 首次调度
    # scheduler.enterabs(first_run_timestamp, 1, job, (scheduler,))
    # try:
    #     scheduler.run()
    # except (KeyboardInterrupt, SystemExit):
    #     print("调度器已停止")