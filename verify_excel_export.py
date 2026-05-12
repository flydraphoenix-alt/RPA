"""
验证脚本：测试 Excel 导出功能
这个脚本模拟爬虫数据并验证导出功能是否正常工作
"""

import sys
import os
from datetime import datetime

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.scrapers.eastmoney_scraper import EastmoneyScraper


def test_excel_export():
    """测试 Excel 导出功能"""
    print("="*60)
    print("东财爬虫 - Excel 导出测试")
    print("="*60)
    
    scraper = EastmoneyScraper(use_playwright=True)
    
    # 模拟爬虫数据
    print("\n1. 模拟爬虫结果...")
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
        },
        {
            "code": "000001",
            "latest_price": "9.45",
            "bid_price": "9.44",
            "ask_price": "9.46",
            "volume": "456789123",
            "change_percent": "+0.53%",
            "timestamp": datetime.now().isoformat()
        }
    ]
    
    print(f"✓ 模拟了 {len(scraper.results)} 条数据")
    for result in scraper.results:
        print(f"  - {result['code']}: {result['latest_price']}")
    
    # 导出到 Excel
    print("\n2. 导出到 Excel...")
    os.makedirs("output", exist_ok=True)
    
    output_file = "output/eastmoney_results_verification.xlsx"
    success = scraper.export_to_excel(output_file)
    
    if success:
        print(f"✓ 导出成功！")
        print(f"  文件位置: {output_file}")
        
        # 检查文件是否存在
        if os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            print(f"  文件大小: {file_size} 字节")
            print(f"✓ 文件验证成功")
        else:
            print(f"✗ 文件不存在")
    else:
        print(f"✗ 导出失败")
    
    print("\n3. 多次运行稳定性测试...")
    
    run_results = []
    
    for run_num in range(3):
        print(f"\n  运行 #{run_num + 1}...")
        
        # 清空结果，重新填充模拟数据
        scraper.results = [
            {
                "code": "601336",
                "latest_price": f"{14.20 + run_num * 0.01:.2f}",  # 略微变化
                "bid_price": f"{14.19 + run_num * 0.01:.2f}",
                "ask_price": f"{14.21 + run_num * 0.01:.2f}",
                "volume": str(123456789 + run_num * 1000),
                "change_percent": f"+{2.15 + run_num * 0.1:.2f}%",
                "timestamp": datetime.now().isoformat()
            },
            {
                "code": "588200",
                "latest_price": f"{2.55 + run_num * 0.01:.2f}",
                "bid_price": f"{2.54 + run_num * 0.01:.2f}",
                "ask_price": f"{2.56 + run_num * 0.01:.2f}",
                "volume": str(987654321 + run_num * 1000),
                "change_percent": f"{-1.05 + run_num * 0.1:.2f}%",
                "timestamp": datetime.now().isoformat()
            }
        ]
        
        # 导出
        output_file = f"output/eastmoney_results_run{run_num + 1}.xlsx"
        success = scraper.export_to_excel(output_file)
        
        if success:
            file_size = os.path.getsize(output_file)
            print(f"    ✓ 运行 #{run_num + 1} 成功 ({file_size} 字节)")
            
            # 记录结果
            run_results.append({
                "run": run_num + 1,
                "file": output_file,
                "size": file_size,
                "data": scraper.results.copy()
            })
        else:
            print(f"    ✗ 运行 #{run_num + 1} 失败")
    
    # 验证数据一致性
    if len(run_results) >= 2:
        print("\n4. 数据一致性检查...")
        
        # 比较所有运行的数据
        consistent = True
        for code in ["601336", "588200"]:
            prices = []
            for run_result in run_results:
                for data in run_result['data']:
                    if data['code'] == code:
                        try:
                            price = float(data['latest_price'])
                            prices.append(price)
                        except (ValueError, TypeError):
                            pass
            
            if prices:
                min_price = min(prices)
                max_price = max(prices)
                diff = max_price - min_price
                
                print(f"  {code}:")
                print(f"    价格范围: {min_price:.2f} - {max_price:.2f}")
                print(f"    波动: ±{diff/2:.4f}元")
                
                if diff > 1.0:
                    consistent = False
                    print(f"    ⚠ 波动较大（可能是正常的市场波动）")
                else:
                    print(f"    ✓ 数据一致")
        
        if consistent:
            print("\n✓ 整体数据一致性良好")
        else:
            print("\n⚠ 数据有波动（可能是市场波动）")
    
    print("\n" + "="*60)
    print("验证完成！")
    print("="*60)
    print("\n生成的文件:")
    for filename in sorted(os.listdir("output")):
        if "eastmoney_results" in filename and ".xlsx" in filename:
            filepath = os.path.join("output", filename)
            size = os.path.getsize(filepath)
            print(f"  - {filename} ({size} 字节)")


if __name__ == "__main__":
    test_excel_export()
