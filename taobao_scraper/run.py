"""
爬虫启动入口

用法:
    # 单关键词
    python run.py --keywords "手机" --max-pages 50

    # 多关键词
    python run.py --keywords "手机,电脑,耳机" --max-pages 100

    # 按销量排序
    python run.py --keywords "运动鞋" --max-pages 50 --sort sale-desc

    # 断点续爬 (中断后再次启动, 加 --resume)
    python run.py --keywords "手机" --max-pages 100 --resume
"""
import scrapy
import argparse
import sys
from pathlib import Path

# 让脚本能找到 taobao_scraper 包
sys.path.insert(0, str(Path(__file__).resolve().parent))

from scrapy.cmdline import execute

from taobao_scraper.config import settings as cfg


def main():
    parser = argparse.ArgumentParser(description="淘宝商品爬虫")
    parser.add_argument(
        "--keywords",
        default="手机",
        help="搜索关键词, 多个用逗号分隔 (默认: 手机)",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=100,
        help="每个关键词最大爬取页数, 1 页 = 44 个商品 (默认: 100)",
    )
    parser.add_argument(
        "--sort",
        default="default",
        choices=["default", "sale-desc", "price-asc", "price-desc"],
        help="排序方式 (默认: default=综合)",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="断点续爬: 从上次中断的地方继续 (不会重复爬已完成的请求)",
    )
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="从头开始, 清空旧的 jobdir 状态",
    )
    args = parser.parse_args()

    # 处理 jobdir
    jobdir = Path(cfg.JOB_DIR) / "taobao"
    if args.fresh and jobdir.exists():
        import shutil
        shutil.rmtree(jobdir)
        print(f"🗑️  已清空旧状态: {jobdir}")

    if args.resume:
        if not jobdir.exists():
            print(f"⚠️  没有找到断点目录: {jobdir}, 将从头开始")
        else:
            print(f"🔄 断点续爬, 状态目录: {jobdir}")

    jobdir.mkdir(parents=True, exist_ok=True)

    # 拼装 scrapy 命令行
    cmd = [
        "scrapy",
        "crawl",
        "taobao",
        "-a", f"keywords={args.keywords}",
        "-a", f"max_pages={args.max_pages}",
        "-a", f"sort={args.sort}",
        "-s", f"JOBDIR={jobdir}",
    ]

    print(f"\n🚀 启动爬虫: {cmd}\n")
    execute(cmd)


if __name__ == "__main__":
    main()
