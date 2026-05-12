"""
最终验证脚本：运行所有测试并验证爬虫功能
"""

import os
import subprocess
import sys
from pathlib import Path


def run_command(cmd, description):
    """运行命令并显示结果"""
    print(f"\n{'='*60}")
    print(f"{description}")
    print(f"{'='*60}")
    print(f"执行: {cmd}\n")
    
    result = subprocess.run(cmd, shell=True, cwd="e:\\RPA", capture_output=True, text=True)
    
    if result.stdout:
        print(result.stdout)
    
    if result.returncode != 0 and result.stderr:
        print("错误:", result.stderr)
    
    return result.returncode == 0


def main():
    """主验证流程"""
    print("="*60)
    print("东财网股票数据爬虫 - 最终验证")
    print("="*60)
    
    success = True
    
    # 1. 运行单元测试
    if not run_command(
        "python -m pytest tests/test_eastmoney_scraper.py -v --tb=short",
        "Step 1: 单元测试"
    ):
        success = False
        print("⚠ 单元测试失败")
    else:
        print("✓ 单元测试通过")
    
    # 2. 运行集成测试
    if not run_command(
        "python -m pytest tests/test_eastmoney_integration.py -v --tb=short",
        "Step 2: 集成测试"
    ):
        success = False
        print("⚠ 集成测试失败")
    else:
        print("✓ 集成测试通过")
    
    # 3. 验证 Excel 导出
    if not run_command(
        "python verify_excel_export.py",
        "Step 3: Excel 导出验证"
    ):
        success = False
        print("⚠ Excel 导出验证失败")
    else:
        print("✓ Excel 导出验证通过")
    
    # 4. 检查生成的 Excel 文件
    print(f"\n{'='*60}")
    print("Step 4: 检查生成的文件")
    print(f"{'='*60}\n")
    
    output_dir = Path("output")
    excel_files = list(output_dir.glob("eastmoney_results*.xlsx"))
    
    if excel_files:
        print(f"✓ 找到 {len(excel_files)} 个 Excel 文件:")
        for f in sorted(excel_files):
            size = f.stat().st_size
            print(f"  - {f.name} ({size} 字节)")
    else:
        print("✗ 未找到 Excel 文件")
        success = False
    
    # 5. 检查源代码
    print(f"\n{'='*60}")
    print("Step 5: 检查源代码文件")
    print(f"{'='*60}\n")
    
    required_files = [
        "src/scrapers/__init__.py",
        "src/scrapers/eastmoney_config.py",
        "src/scrapers/eastmoney_scraper.py",
        "tests/test_eastmoney_scraper.py",
        "tests/test_eastmoney_integration.py",
        "docs/EASTMONEY_SCRAPER_GUIDE.md",
    ]
    
    all_exist = True
    for filepath in required_files:
        full_path = Path(filepath)
        if full_path.exists():
            size = full_path.stat().st_size
            print(f"✓ {filepath} ({size} 字节)")
        else:
            print(f"✗ {filepath} 缺失")
            all_exist = False
    
    if not all_exist:
        success = False
    
    # 6. 检查代码导入
    print(f"\n{'='*60}")
    print("Step 6: 检查模块导入")
    print(f"{'='*60}\n")
    
    try:
        from src.scrapers.eastmoney_scraper import EastmoneyScraper
        from src.scrapers.eastmoney_config import STOCK_CODES, STOCK_SELECTORS
        print("✓ 爬虫模块导入成功")
        print(f"✓ 配置加载成功 (股票代码: {STOCK_CODES})")
        print(f"✓ 选择器已配置: {len(STOCK_SELECTORS)} 个")
    except ImportError as e:
        print(f"✗ 模块导入失败: {e}")
        success = False
    
    # 7. 最终总结
    print(f"\n{'='*60}")
    print("最终验证结果")
    print(f"{'='*60}\n")
    
    if success:
        print("✓✓✓ 所有验证通过！✓✓✓")
        print("\n东财网股票爬虫已准备好使用：")
        print("  1. 配置: src/scrapers/eastmoney_config.py")
        print("  2. 爬虫: src/scrapers/eastmoney_scraper.py")
        print("  3. 运行: python src/scrapers/eastmoney_scraper.py")
        print("  4. 文档: docs/EASTMONEY_SCRAPER_GUIDE.md")
        return 0
    else:
        print("✗✗✗ 验证失败 ✗✗✗")
        print("请检查上述错误信息")
        return 1


if __name__ == "__main__":
    sys.exit(main())
