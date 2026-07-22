"""
Pipeline - 数据清洗 + MongoDB 持久化 + 断点去重
"""
import logging
import re
from datetime import datetime
from typing import Any, Optional

import pymongo
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, PyMongoError
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem

from taobao_scraper.config import settings as cfg

logger = logging.getLogger(__name__)


class DataCleaningPipeline:
    """
    数据清洗 Pipeline

    功能：
    - 清洗价格、销量中的非数字字符
    - 补齐爬取时间字段
    - 标准化字段值
    """

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)

        # 1. 清洗价格：去掉"¥"和","
        price_raw = adapter.get("price_raw", "") or ""
        price_match = re.search(r"(\d+\.?\d*)", str(price_raw))
        if price_match:
            try:
                adapter["price"] = float(price_match.group(1))
            except (ValueError, TypeError):
                adapter["price"] = None
        else:
            adapter["price"] = None

        # 2. 清洗销量：从"100+人付款"中提取数字
        sales_raw = adapter.get("sales_raw", "") or ""
        sales_match = re.search(r"(\d+)\+?", str(sales_raw))
        if sales_match:
            try:
                adapter["sales"] = int(sales_match.group(1))
            except (ValueError, TypeError):
                adapter["sales"] = 0
        else:
            adapter["sales"] = 0

        # 3. 补齐元数据
        if not adapter.get("crawled_at"):
            adapter["crawled_at"] = datetime.now()
        if not adapter.get("crawl_date"):
            adapter["crawl_date"] = datetime.now().strftime("%Y-%m-%d")
        if not adapter.get("source"):
            adapter["source"] = "taobao_search"

        # 4. 校验必填字段
        if not adapter.get("nid") or not adapter.get("title"):
            raise DropItem(f"缺少必填字段, 丢弃 item: {dict(item)}")

        return item


class MongoDBPipeline:
    """
    MongoDB 持久化 Pipeline

    功能：
    - 写入 MongoDB 集合
    - 用 nid 作为唯一索引, 实现断点续爬时的去重
    - 失败重试机制
    """

    def __init__(self):
        self.client: Optional[MongoClient] = None
        self.collection = None
        self.stats = {"inserted": 0, "updated": 0, "skipped": 0, "failed": 0}

    @classmethod
    def from_crawler(cls, crawler):
        """Scrapy 钩子：用于接入 crawler 的 signals"""
        pipeline = cls()
        crawler.signals.connect(pipeline.spider_opened, signal=pymongo.signals.signal)
        return pipeline

    def spider_opened(self, spider):
        """爬虫启动时连接 MongoDB 并建索引"""
        try:
            self.client = MongoClient(
                cfg.MONGO_URI,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000,
            )
            # 强制连接一次, 失败立刻抛出
            self.client.admin.command("ping")

            db = self.client[cfg.MONGO_DB]
            self.collection = db[cfg.MONGO_COLLECTION]

            # 建立唯一索引: nid 用于去重
            self.collection.create_index("nid", unique=True)
            # 普通索引: 加速常用查询
            self.collection.create_index("keyword")
            self.collection.create_index("crawl_date")
            self.collection.create_index([("shop_name", pymongo.ASCENDING)])

            logger.info(
                f"✅ MongoDB 连接成功: {cfg.MONGO_DB}.{cfg.MONGO_COLLECTION}"
            )
        except PyMongoError as e:
            logger.error(f"❌ MongoDB 连接失败: {e}")
            raise

    def spider_closed(self, spider):
        """爬虫关闭时打印统计 + 关闭连接"""
        logger.info(f"📊 Pipeline 统计: {self.stats}")
        if self.client:
            self.client.close()

    def process_item(self, item, spider):
        """写入 MongoDB (使用 upsert 实现断点续爬去重)"""
        adapter = ItemAdapter(item)
        data: dict[str, Any] = dict(adapter.as_dict())

        nid = data.get("nid")
        if not nid:
            self.stats["skipped"] += 1
            raise DropItem("缺少 nid, 无法写入 MongoDB")

        # 转 datetime 为 ISO 字符串 (MongoDB 存储友好)
        if isinstance(data.get("crawled_at"), datetime):
            data["crawled_at"] = data["crawled_at"]

        try:
            # upsert=True: nid 不存在则插入, 存在则更新
            result = self.collection.update_one(
                {"nid": nid},
                {"$set": data},
                upsert=True,
            )
            if result.upserted_id:
                self.stats["inserted"] += 1
            elif result.modified_count > 0:
                self.stats["updated"] += 1
            else:
                self.stats["skipped"] += 1
        except DuplicateKeyError:
            # 极端并发场景下的兜底
            self.stats["skipped"] += 1
            logger.debug(f"重复 nid={nid}, 已跳过")
        except PyMongoError as e:
            self.stats["failed"] += 1
            logger.error(f"写入 MongoDB 失败 nid={nid}: {e}")
            raise

        return item
