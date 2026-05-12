"""
集成测试：完整的爬虫流程验证
"""

import pytest
import sys
import os
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.scrapers.eastmoney_scraper import EastmoneyScraper
from src.scrapers import eastmoney_config


@pytest.mark.integration
class TestEastmoneyIntegration:
    """集成测试"""
    
    @pytest.fixture
    def scraper(self):
        """创建爬虫实例"""
        scraper = EastmoneyScraper(use_playwright=True)
        yield scraper
        # 清理
        if scraper.browser:
            try:
                scraper.stop()
            except:
                pass
    
    def test_scraper_initialization(self, scraper):
        """测试爬虫初始化"""
        assert scraper is not None
        assert scraper.results == []
    
    def test_results_export_format(self, scraper):
        """测试结果导出格式"""
        # 模拟一些结果
        scraper.results = [
            {
                "code": "601336",
                "latest_price": "14.23",
                "bid_price": "14.22",
                "ask_price": "14.24",
                "volume": "123456789",
                "change_percent": "+2.15%",
                "timestamp": datetime.now().isoformat()
            },
            {
                "code": "588200",
                "latest_price": "2.56",
                "bid_price": "2.55",
                "ask_price": "2.57",
                "volume": "987654321",
                "change_percent": "-1.05%",
                "timestamp": datetime.now().isoformat()
            }
        ]
        
        # 导出到临时文件
        test_output = "output/test_integration_output.xlsx"
        os.makedirs("output", exist_ok=True)
        success = scraper.export_to_excel(test_output)
        
        assert success
        assert os.path.exists(test_output)
        
        # 清理
        if os.path.exists(test_output):
            os.remove(test_output)


@pytest.mark.integration
def test_scraper_workflow_basic():
    """测试基本工作流（不需要真实爬虫）"""
    scraper = EastmoneyScraper(use_playwright=True)
    
    # 测试初始化
    assert scraper.use_playwright == True
    assert len(scraper.results) == 0
    
    # 模拟导出
    scraper.results = [
        {
            "code": "601336",
            "latest_price": "14.23",
            "bid_price": "14.22",
            "ask_price": "14.24",
            "volume": "123456789",
            "change_percent": "+2.15%",
            "timestamp": datetime.now().isoformat()
        }
    ]
    
    # 测试导出
    test_output = "output/test_basic_workflow.xlsx"
    os.makedirs("output", exist_ok=True)
    success = scraper.export_to_excel(test_output)
    
    assert success
    assert os.path.exists(test_output)
    
    # 清理
    if os.path.exists(test_output):
        os.remove(test_output)


class TestIntegrationConfiguration:
    """集成测试配置验证"""
    
    def test_all_selectors_have_values(self):
        """测试所有选择器都有值"""
        for key, selector in eastmoney_config.STOCK_SELECTORS.items():
            assert selector, f"Selector for {key} is empty"
    
    def test_stock_codes_not_empty(self):
        """测试股票代码列表不为空"""
        assert len(eastmoney_config.STOCK_CODES) > 0
        assert all(isinstance(code, str) for code in eastmoney_config.STOCK_CODES)
        assert all(len(code) > 0 for code in eastmoney_config.STOCK_CODES)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
