"""东财网爬虫配置"""

# 基础 URL
EASTMONEY_HOME = "https://www.eastmoney.com"
EASTMONEY_QUOTE_URL_TEMPLATE = "https://quote.eastmoney.com/sz{code}.html"

# 搜索框和按钮选择器（从网页拾取器验证得出）
# 东财首页搜索框通常为 input.search-text，搜索按钮为 a.search-btn 或类似
SEARCH_INPUT_SELECTOR = "input.search-text"  # 搜索框输入
SEARCH_BUTTON_SELECTOR = "a.search-btn"  # 搜索按钮（或使用 Enter 键）

# 股票数据表格选择器（从网页拾取器验证得出）
# 东财行情页面通常在 div.stock-detail 或类似容器中
STOCK_SELECTORS = {
    "latest_price": "div[id='stockPage'] span[class='price']",      # 最新价（常见在 f_price 或类似）
    "bid_price": "span[class='bid-price']",     # 买一价（可能需要从表格中提取）
    "ask_price": "span[class='ask-price']",     # 卖一价（可能需要从表格中提取）
    "volume": "span[class='volume']",     # 成交量
    "change_percent": "span[class='percent']",   # 涨幅（通常在百分比span中）
}

# 查询的股票列表
STOCK_CODES = ["601336", "588200"]

# 等待时间（秒）
PAGE_LOAD_TIMEOUT = 10
ELEMENT_WAIT_TIMEOUT = 5
DATA_UPDATE_WAIT = 2  # 等待数据加载完成

# Excel 输出配置
EXCEL_OUTPUT_PATH = "output/eastmoney_results.xlsx"
