# 创建运行文件
# D:\python_files\pythonProject\Taobao / run_crawler.py
# !/usr/bin/env python3
"""淘宝爬虫运行入口"""

import os
import sys
import argparse
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from Taobao.spiders.taobao import TaobaoSpider


def main():
    parser = argparse.ArgumentParser(description='淘宝爬虫运行入口')
    parser.add_argument(
        '--keywords',
        type=str,
        default='电脑,手机,衣服',
        help='要爬取的商品关键词，用逗号分隔，如：电脑,手机,衣服'
    )
    parser.add_argument(
        '--count',
        type=int,
        default=20000,
        help='目标爬取数量（默认20000条）'
    )
    parser.add_argument(
        '--log-level',
        type=str,
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='日志级别'
    )

    args = parser.parse_args()

    # 设置环境变量
    os.environ.setdefault('SCRAPY_SETTINGS_MODULE', 'Taobao.settings')

    # 获取配置
    settings = get_project_settings()
    settings.set('CLOSESPIDER_ITEMCOUNT', args.count)
    settings.set('LOG_LEVEL', args.log_level)

    # 创建爬虫进程
    process = CrawlerProcess(settings)

    # 启动爬虫
    process.crawl(TaobaoSpider, keywords=args.keywords)

    # 开始爬取
    process.start()


if __name__ == '__main__':
    main()