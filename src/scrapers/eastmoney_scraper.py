"""
东财网股票数据爬虫
支持：搜索股票、提取实时行情、导出 Excel
"""

import logging
from typing import List, Dict, Optional
from datetime import datetime
import time
import os

try:
    from playwright.sync_api import sync_playwright, Page, Browser
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

from src.scrapers.eastmoney_config import (
    EASTMONEY_HOME, SEARCH_INPUT_SELECTOR, SEARCH_BUTTON_SELECTOR,
    STOCK_SELECTORS, PAGE_LOAD_TIMEOUT, ELEMENT_WAIT_TIMEOUT,
    DATA_UPDATE_WAIT, EXCEL_OUTPUT_PATH
)

logger = logging.getLogger(__name__)


class EastmoneyScraper:
    """东财网爬虫"""
    
    def __init__(self, use_playwright: bool = True):
        """
        初始化爬虫
        
        Args:
            use_playwright: 使用 Playwright (True) 或 Selenium (False)
        """
        self.use_playwright = use_playwright
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.driver = None  # Selenium WebDriver
        self.results: List[Dict] = []
        self.playwright_instance = None
        
        logger.info(f"Initializing EastmoneyScraper with {'Playwright' if use_playwright else 'Selenium'}")
    
    def start(self):
        """启动浏览器"""
        try:
            if self.use_playwright:
                if not PLAYWRIGHT_AVAILABLE:
                    raise ImportError("Playwright not installed. Install with: pip install playwright")
                self.playwright_instance = sync_playwright().start()
                self.browser = self.playwright_instance.chromium.launch(headless=False)
                self.page = self.browser.new_page()
            else:
                if not SELENIUM_AVAILABLE:
                    raise ImportError("Selenium not installed. Install with: pip install selenium")
                self.driver = webdriver.Chrome()
            logger.info("Browser started")
        except Exception as e:
            logger.error(f"Failed to start browser: {e}")
            raise
    
    def stop(self):
        """关闭浏览器"""
        try:
            if self.use_playwright:
                if self.page:
                    self.page.close()
                if self.browser:
                    self.browser.close()
                if self.playwright_instance:
                    self.playwright_instance.stop()
            else:
                if self.driver:
                    self.driver.quit()
            logger.info("Browser stopped")
        except Exception as e:
            logger.error(f"Failed to stop browser: {e}")
    
    def open_home(self) -> bool:
        """打开东财首页"""
        try:
            logger.info(f"Opening {EASTMONEY_HOME}")
            if self.use_playwright:
                self.page.goto(EASTMONEY_HOME, wait_until="networkidle", timeout=PAGE_LOAD_TIMEOUT * 1000)
            else:
                self.driver.get(EASTMONEY_HOME)
                self.driver.implicitly_wait(PAGE_LOAD_TIMEOUT)
            logger.info("Home page loaded")
            return True
        except Exception as e:
            logger.error(f"Failed to open home page: {e}")
            return False
    
    def search_stock(self, code: str) -> bool:
        """搜索股票代码"""
        try:
            logger.info(f"Searching for stock code: {code}")
            
            if self.use_playwright:
                # 填充搜索框
                search_input = self.page.query_selector(SEARCH_INPUT_SELECTOR)
                if not search_input:
                    logger.error(f"Search input not found with selector: {SEARCH_INPUT_SELECTOR}")
                    return False
                search_input.clear()
                search_input.fill(code)
                
                # 点击搜索或按 Enter
                if SEARCH_BUTTON_SELECTOR:
                    self.page.click(SEARCH_BUTTON_SELECTOR)
                else:
                    search_input.press("Enter")
                
                # 等待页面加载
                self.page.wait_for_load_state("networkidle")
                time.sleep(DATA_UPDATE_WAIT)
            else:
                # Selenium 实现
                search_input = self.driver.find_element("xpath", SEARCH_INPUT_SELECTOR)
                search_input.clear()
                search_input.send_keys(code)
                
                if SEARCH_BUTTON_SELECTOR:
                    self.driver.find_element("xpath", SEARCH_BUTTON_SELECTOR).click()
                else:
                    search_input.submit()
                
                WebDriverWait(self.driver, PAGE_LOAD_TIMEOUT).until(
                    EC.presence_of_element_located(("xpath", STOCK_SELECTORS["latest_price"]))
                )
            
            logger.info(f"Stock {code} search completed")
            return True
        except Exception as e:
            logger.error(f"Failed to search stock {code}: {e}")
            return False
    
    def extract_stock_data(self, code: str) -> Optional[Dict]:
        """提取股票实时行情数据"""
        try:
            logger.info(f"Extracting data for stock {code}")
            
            data = {"code": code, "timestamp": datetime.now().isoformat()}
            
            if self.use_playwright:
                # Playwright 提取
                for key, selector in STOCK_SELECTORS.items():
                    try:
                        element = self.page.query_selector(selector)
                        if element:
                            data[key] = element.inner_text().strip()
                        else:
                            logger.warning(f"Selector not found for {key}: {selector}")
                            data[key] = "N/A"
                    except Exception as e:
                        logger.warning(f"Failed to extract {key}: {e}")
                        data[key] = "ERROR"
            else:
                # Selenium 提取
                for key, selector in STOCK_SELECTORS.items():
                    try:
                        element = self.driver.find_element("xpath", selector)
                        data[key] = element.text.strip()
                    except Exception as e:
                        logger.warning(f"Failed to extract {key}: {e}")
                        data[key] = "ERROR"
            
            logger.info(f"Data extracted: {data}")
            return data
        except Exception as e:
            logger.error(f"Failed to extract data for {code}: {e}")
            return None
    
    def query_stock(self, code: str) -> Optional[Dict]:
        """查询单个股票的完整流程"""
        try:
            # 打开首页
            if not self.open_home():
                return None
            
            # 搜索
            if not self.search_stock(code):
                return None
            
            # 提取数据
            return self.extract_stock_data(code)
        except Exception as e:
            logger.error(f"Failed to query stock {code}: {e}")
            return None
    
    def query_stocks(self, codes: List[str]) -> List[Dict]:
        """查询多个股票"""
        self.results = []
        for code in codes:
            data = self.query_stock(code)
            if data:
                self.results.append(data)
        return self.results
    
    def export_to_excel(self, output_path: Optional[str] = None) -> bool:
        """导出结果到 Excel"""
        try:
            if not OPENPYXL_AVAILABLE:
                logger.error("openpyxl not installed. Install with: pip install openpyxl")
                return False
            
            output_path = output_path or EXCEL_OUTPUT_PATH
            logger.info(f"Exporting to {output_path}")
            
            if not self.results:
                logger.warning("No results to export")
                return False
            
            # 创建输出目录
            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "东财行情"
            
            # 写入表头
            headers = ["股票代码", "最新价", "买一价", "卖一价", "成交量", "涨幅", "查询时间"]
            ws.append(headers)
            
            # 格式化表头
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(color="FFFFFF", bold=True)
            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            
            # 写入数据行
            for result in self.results:
                row = [
                    result.get("code", ""),
                    result.get("latest_price", ""),
                    result.get("bid_price", ""),
                    result.get("ask_price", ""),
                    result.get("volume", ""),
                    result.get("change_percent", ""),
                    result.get("timestamp", ""),
                ]
                ws.append(row)
            
            # 调整列宽
            ws.column_dimensions["A"].width = 12
            ws.column_dimensions["B"].width = 12
            ws.column_dimensions["C"].width = 12
            ws.column_dimensions["D"].width = 12
            ws.column_dimensions["E"].width = 15
            ws.column_dimensions["F"].width = 12
            ws.column_dimensions["G"].width = 20
            
            # 居中对齐
            for row in ws.iter_rows(min_row=2, max_row=len(self.results) + 1):
                for cell in row:
                    cell.alignment = Alignment(horizontal="center", vertical="center")
            
            wb.save(output_path)
            logger.info(f"Excel exported to {output_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to export to Excel: {e}")
            return False


def main():
    """主函数 - 演示脚本使用"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    scraper = EastmoneyScraper(use_playwright=True)
    
    try:
        scraper.start()
        
        # 查询多个股票
        codes = ["601336", "588200"]
        results = scraper.query_stocks(codes)
        
        # 导出到 Excel
        scraper.export_to_excel()
        
        print("\n" + "="*60)
        print("查询完成！")
        print("="*60)
        for result in results:
            print(f"\n股票代码: {result.get('code')}")
            print(f"  最新价: {result.get('latest_price')}")
            print(f"  买一价: {result.get('bid_price')}")
            print(f"  卖一价: {result.get('ask_price')}")
            print(f"  成交量: {result.get('volume')}")
            print(f"  涨幅: {result.get('change_percent')}")
            print(f"  查询时间: {result.get('timestamp')}")
        
        print(f"\nExcel 已导出到: {EXCEL_OUTPUT_PATH}")
    
    finally:
        scraper.stop()


def test_multiple_runs():
    """测试脚本多次运行的稳定性"""
    logging.basicConfig(level=logging.INFO)
    
    run_results = []
    
    for run_num in range(3):  # 运行 3 次
        print(f"\n{'='*60}")
        print(f"运行 #{run_num + 1}")
        print(f"{'='*60}")
        
        scraper = EastmoneyScraper(use_playwright=True)
        
        try:
            scraper.start()
            
            # 查询多个股票
            codes = ["601336", "588200"]
            results = scraper.query_stocks(codes)
            
            # 记录结果
            run_results.append({
                "run": run_num + 1,
                "results": results,
                "timestamp": datetime.now()
            })
            
            # 导出到不同文件
            output_file = f"output/eastmoney_results_run{run_num + 1}.xlsx"
            scraper.export_to_excel(output_file)
            
            print(f"✓ 运行 #{run_num + 1} 完成")
            print(f"  导出文件: {output_file}")
        
        except Exception as e:
            logger.error(f"Run #{run_num + 1} failed: {e}")
        
        finally:
            scraper.stop()
        
        # 每次运行之间等待 5 秒
        if run_num < 2:
            time.sleep(5)
    
    # 验证多次运行的一致性
    if run_results:
        print(f"\n{'='*60}")
        print("多次运行验证结果")
        print(f"{'='*60}")
        
        for run_result in run_results:
            print(f"\n运行 #{run_result['run']} - {run_result['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
            for result in run_result['results']:
                print(f"  {result['code']}: 最新价={result['latest_price']}, "
                      f"买一={result['bid_price']}, 卖一={result['ask_price']}")
        
        # 验证数据稳定性
        print(f"\n{'='*60}")
        print("数据稳定性检查")
        print(f"{'='*60}")
        
        if run_results[0]['results']:
            code_prices = {}
            for run_result in run_results:
                for result in run_result['results']:
                    code = result['code']
                    if code not in code_prices:
                        code_prices[code] = []
                    try:
                        price = float(result['latest_price'])
                        code_prices[code].append(price)
                    except (ValueError, TypeError):
                        pass
            
            for code, prices in code_prices.items():
                if prices:
                    min_price = min(prices)
                    max_price = max(prices)
                    variance = max_price - min_price
                    print(f"{code} 最新价范围: {min_price:.2f} - {max_price:.2f}")
                    print(f"  价格波动范围: ±{variance/2:.2f}元")
                    
                    if variance < 1.0:
                        print(f"  ✓ 数据稳定性良好")
                    else:
                        print(f"  ⚠ 注意：股票价格波动较大，可能是市场实时波动")


if __name__ == "__main__":
    # 运行演示和多次运行测试
    main()
    
    print("\n\n" + "="*60)
    print("启动多次运行稳定性测试...")
    print("="*60)
    test_multiple_runs()
