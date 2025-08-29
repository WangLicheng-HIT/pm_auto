from py_clob_client.client import ClobClient
from py_clob_client.clob_types import OrderArgs, OrderType
from py_clob_client.order_builder.constants import BUY
import datetime
import pytz
import requests

host: str = "https://clob.polymarket.com"
key: str = "0xe27cff0aceb9670114eceadc13866ec46e868cbaaefa60af6423d881fb5f4ae2" #This is your Private Key. Export from https://reveal.magic.link/polymarket or from your Web3 Application
chain_id: int = 137 #No need to adjust this
POLYMARKET_PROXY_ADDRESS: str = '0xa7DcC5B8Fd28C5BC991B01604d071edc9B99E407' #This is the address listed below your profile picture when using the Polymarket site.

#Select from the following 3 initialization options to matches your login method, and remove any unused lines so only one client is initialized.

### Initialization of a client using a Polymarket Proxy associated with an Email/Magic account. If you login with your email use this example.
client = ClobClient(host, key=key, chain_id=chain_id, signature_type=1, funder=POLYMARKET_PROXY_ADDRESS)

# ### Initialization of a client using a Polymarket Proxy associated with a Browser Wallet(Metamask, Coinbase Wallet, etc)
# client = ClobClient(host, key=key, chain_id=chain_id, signature_type=2, funder=POLYMARKET_PROXY_ADDRESS)
#
# ### Initialization of a client that trades directly from an EOA.
# client = ClobClient(host, key=key, chain_id=chain_id)

## Create and sign a limit order buying 5 tokens for 0.010c each
#Refer to the Markets API documentation to locate a tokenID: https://docs.polymarket.com/developers/gamma-markets-api/get-markets
client.set_api_creds(client.create_or_derive_api_creds())

yesterday = (datetime.datetime.now() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
today = datetime.datetime.now().strftime("%Y-%m-%d")

# 处理默认日期
event_date = yesterday
end_date = today

# 构造带时区的完整时间字符串 (UTC时间 16:00 对应北京时间 00:00)
event_start_time = f"{event_date}T16:00:00Z"
end_time = datetime.datetime.now(pytz.UTC).strftime('%Y-%m-%dT%H:%M:%SZ')

# 关键：将日期转换为「英文月份-数字日」格式（如 august-11）
try:
    # 字符串转datetime（格式：YYYY-MM-DD）
    end_date_obj = datetime.datetime.strptime(end_date, "%Y-%m-%d")
except ValueError:
    print(f"日期格式错误！请使用 'YYYY-MM-DD' 格式，当前输入: {end_date}")

# 生成英文月份-日格式（如 august-11）
month_name = end_date_obj.strftime("%B").lower()  # 英文月份（小写）
day = end_date_obj.strftime("%d").lstrip('0')  # 去除日的前导零（如 05→5）
name = 'bitcoin' # 'ethereum'
url = f"https://gamma-api.polymarket.com/markets?slug={name}-up-or-down-on-{month_name}-{day}"
response = requests.get(url)
print(response.json())

