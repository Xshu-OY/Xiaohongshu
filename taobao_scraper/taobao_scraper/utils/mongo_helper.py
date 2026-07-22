"""
MongoDB 数据查询辅助脚本

用法:
    python -m taobao_scraper.utils.mongo_helper --stats
    python -m taobao_scraper.utils.mongo_helper --keyword 手机 --limit 5
    python -m taobao_scraper.utils.mongo_helper --export out.json
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

# 让脚本可以直接运行
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from taobao_scraper.taobao_scraper import settings  # noqa: E402
import pymongo  # noqa: E402


def get_collection():
    client = pymongo.MongoClient(settings.MONGO_URI)
    db = client[settings.MONGO_DB]
    return client, db[settings.MONGO_COLLECTION]


def show_stats():
    """显示数据统计"""
    client, col = get_collection()
    total = col.count_documents({})
    print(f"\n{'='*60}")
    print(f"📊 MongoDB 统计: {settings.MONGO_DB}.{settings.MONGO_COLLECTION}")
    print(f"{'='*60}")
    print(f"  总商品数: {total}")

    # 按关键词分组
    print(f"\n  按搜索关键词:")
    for doc in col.aggregate([{"$group": {"_id": "$keyword", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}]):
        print(f"    - {doc['_id'] or '(空)'}: {doc['count']} 条")

    # 按日期分组
    print(f"\n  按爬取日期:")
    for doc in col.aggregate([{"$group": {"_id": "$crawl_date", "count": {"$sum": 1}}}, {"$sort": {"_id": -1}}, {"$limit": 7}]):
        print(f"    - {doc['_id']}: {doc['count']} 条")

    # 按店铺 (top 10)
    print(f"\n  Top 10 店铺:")
    for doc in col.aggregate([{"$group": {"_id": "$shop_name", "count": {"$sum": 1}}}, {"$sort": {"count": -1}}, {"$limit": 10}]):
        print(f"    - {doc['_id'] or '(未知)'}: {doc['count']} 条")

    client.close()


def query_items(keyword: str = None, limit: int = 5, shop: str = None):
    """查询商品"""
    client, col = get_collection()
    query = {}
    if keyword:
        query["keyword"] = keyword
    if shop:
        query["shop_name"] = shop

    cursor = col.find(query).limit(limit)
    for i, doc in enumerate(cursor, 1):
        print(f"\n--- 商品 {i} ---")
        print(f"  名称:     {doc.get('title', 'N/A')}")
        print(f"  价格:     ¥{doc.get('price', 'N/A')}")
        print(f"  销量:     {doc.get('sales', 'N/A')}")
        print(f"  店铺:     {doc.get('shop_name', 'N/A')}")
        print(f"  发货地:   {doc.get('location', 'N/A')}")
        print(f"  链接:     {doc.get('product_url', 'N/A')}")
        print(f"  关键词:   {doc.get('keyword', 'N/A')}")
        print(f"  爬取时间: {doc.get('crawled_at', 'N/A')}")
    client.close()


def export_json(output_path: str, keyword: str = None, limit: int = None):
    """导出为 JSON"""
    client, col = get_collection()
    query = {"keyword": keyword} if keyword else {}
    cursor = col.find(query, {"_id": 0})
    if limit:
        cursor = cursor.limit(limit)

    data = []
    for doc in cursor:
        # datetime 转字符串
        if "crawled_at" in doc and isinstance(doc["crawled_at"], datetime):
            doc["crawled_at"] = doc["crawled_at"].isoformat()
        data.append(doc)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ 导出 {len(data)} 条到 {output_path}")
    client.close()


def export_csv(output_path: str, keyword: str = None, limit: int = None):
    """导出为 CSV"""
    import csv
    client, col = get_collection()
    query = {"keyword": keyword} if keyword else {}
    cursor = col.find(query, {"_id": 0})
    if limit:
        cursor = cursor.limit(limit)

    fields = [
        "nid", "title", "price", "sales", "shop_name", "location",
        "product_url", "keyword", "page", "rank", "crawl_date", "crawled_at",
    ]
    with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for doc in cursor:
            if "crawled_at" in doc and isinstance(doc["crawled_at"], datetime):
                doc["crawled_at"] = doc["crawled_at"].isoformat()
            writer.writerow(doc)
    print(f"✅ 导出到 {output_path}")
    client.close()


def drop_collection():
    """⚠️ 清空集合 (慎用)"""
    client, col = get_collection()
    confirm = input(f"⚠️  确认要清空 {settings.MONGO_DB}.{settings.MONGO_COLLECTION} 吗? (yes/no): ")
    if confirm.strip().lower() == "yes":
        result = col.delete_many({})
        print(f"✅ 已删除 {result.deleted_count} 条数据")
    else:
        print("已取消")
    client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="淘宝爬虫 MongoDB 数据工具")
    parser.add_argument("--stats", action="store_true", help="显示统计信息")
    parser.add_argument("--keyword", help="按关键词查询")
    parser.add_argument("--shop", help="按店铺查询")
    parser.add_argument("--limit", type=int, default=5, help="返回条数")
    parser.add_argument("--export", help="导出 JSON 文件路径")
    parser.add_argument("--export-csv", help="导出 CSV 文件路径")
    parser.add_argument("--drop", action="store_true", help="清空集合 (危险!)")
    args = parser.parse_args()

    if args.stats:
        show_stats()
    elif args.keyword or args.shop:
        query_items(keyword=args.keyword, limit=args.limit, shop=args.shop)
    elif args.export:
        export_json(args.export, keyword=args.keyword)
    elif args.export_csv:
        export_csv(args.export_csv, keyword=args.keyword)
    elif args.drop:
        drop_collection()
    else:
        parser.print_help()
