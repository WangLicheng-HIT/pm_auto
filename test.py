import requests

proxies = {
    "http": "http://127.0.0.1:7890",  # 替换为你的代理
    "https": "http://127.0.0.1:7890"
}

try:
    # 测试连接谷歌（需VPN访问）
    response = requests.get("https://www.google.com", proxies=proxies, timeout=10)
    print("代理可用，状态码：", response.status_code)  # 200表示成功
except Exception as e:
    print("代理不可用：", e)

