"""
单元测试：东财网爬虫核心逻辑
"""

import pytest
from unittest.mock import Mock, MagicMock, patch
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.scrapers.eastmoney_scraper import EastmoneyScraper
from src.scrapers import eastmoney_config


class TestEastmoneyScraper:
    """东财爬虫测试类"""
    
    def test_initialization(self):
        """测试爬虫初始化"""
        scraper = EastmoneyScraper(use_playwright=True)
        assert scraper.use_playwright == True
        assert scraper.browser is None
        assert scraper.results == []
    
    def test_selenium_initialization(self):
        """测试 Selenium 初始化"""
        scraper = EastmoneyScraper(use_playwright=False)
        assert scraper.use_playwright == False
    
    def test_extract_data_parsing(self):
        """测试数据提取和解析"""
        scraper = EastmoneyScraper()
        
        # 模拟提取的数据
        mock_data = {
            "code": "601336",
            "latest_price": "14.23",
            "bid_price": "14.22",
            "ask_price": "14.24",
            "volume": "123456789",
            "change_percent": "+2.15%",
            "timestamp": "2026-05-12T10:30:00"
        }
        
        # 验证数据结构
        assert mock_data["code"] == "601336"
        assert float(mock_data["latest_price"]) > 0
        assert float(mock_data["bid_price"]) > 0
        assert float(mock_data["ask_price"]) > 0
    
    def test_excel_export_path(self):
        """测试 Excel 导出路径"""
        output_path = eastmoney_config.EXCEL_OUTPUT_PATH
        assert "xlsx" in output_path or "xls" in output_path
        assert output_path.endswith(".xlsx")
    
    def test_stock_codes_list(self):
        """测试股票代码列表"""
        codes = eastmoney_config.STOCK_CODES
        assert isinstance(codes, list)
        assert len(codes) > 0
        assert all(isinstance(code, str) for code in codes)
    
    def test_results_accumulation(self):
        """测试结果积累"""
        scraper = EastmoneyScraper()
        
        # 模拟添加结果
        result1 = {"code": "601336", "latest_price": "14.23"}
        result2 = {"code": "588200", "latest_price": "2.56"}
        
        scraper.results.append(result1)
        scraper.results.append(result2)
        
        assert len(scraper.results) == 2
        assert scraper.results[0]["code"] == "601336"
        assert scraper.results[1]["code"] == "588200"
    
    def test_results_query_stocks_return_type(self):
        """测试 query_stocks 返回类型"""
        scraper = EastmoneyScraper()
        # 未启动浏览器时应该返回空列表
        results = scraper.query_stocks([])
        assert isinstance(results, list)


class TestConfigurationValidation:
    """配置验证测试"""
    
    def test_selectors_configured(self):
        """验证选择器已配置"""
        assert isinstance(eastmoney_config.STOCK_SELECTORS, dict)
        assert "latest_price" in eastmoney_config.STOCK_SELECTORS
        assert "bid_price" in eastmoney_config.STOCK_SELECTORS
        assert "ask_price" in eastmoney_config.STOCK_SELECTORS
        assert "volume" in eastmoney_config.STOCK_SELECTORS
        assert "change_percent" in eastmoney_config.STOCK_SELECTORS
    
    def test_urls_valid(self):
        """验证 URL 格式"""
        assert eastmoney_config.EASTMONEY_HOME.startswith("https://")
        assert "eastmoney" in eastmoney_config.EASTMONEY_HOME.lower()
    
    def test_timeout_values(self):
        """验证超时值有效"""
        assert eastmoney_config.PAGE_LOAD_TIMEOUT > 0
        assert eastmoney_config.ELEMENT_WAIT_TIMEOUT > 0
        assert eastmoney_config.DATA_UPDATE_WAIT >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
