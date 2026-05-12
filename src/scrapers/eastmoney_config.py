"""东财网爬虫配置"""

# 基础 URL
EASTMONEY_HOME = "https://www.eastmoney.com"
EASTMONEY_QUOTE_URL_TEMPLATE = "https://quote.eastmoney.com/sz{code}.html"

# 搜索框和按钮选择器（从网页拾取器验证得出）
# 这些选择器需要根据实际网页结构填充
SEARCH_INPUT_SELECTOR = "input[id='search_input']"  # 搜索框输入
SEARCH_BUTTON_SELECTOR = "button[class='search-btn']"  # 搜索按钮

# 股票数据表格选择器（从网页拾取器验证得出）
STOCK_SELECTORS = {
    "latest_price": "span[id='price']",      # 最新价
    "bid_price": "td[data-field='bid']",     # 买一价
    "ask_price": "td[data-field='ask']",     # 卖一价
    "volume": "td[data-field='volume']",     # 成交量
    "change_percent": "span[id='change']",   # 涨幅
}

# 查询的股票列表
STOCK_CODES = ["601336", "588200"]

# 等待时间（秒）
PAGE_LOAD_TIMEOUT = 10
ELEMENT_WAIT_TIMEOUT = 5
DATA_UPDATE_WAIT = 2  # 等待数据加载完成

# Excel 输出配置
EXCEL_OUTPUT_PATH = "output/eastmoney_results.xlsx"
