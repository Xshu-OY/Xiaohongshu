# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter

import json
import pymongo
from itemadapter import ItemAdapter

class DouyinDataPipeline:
    """保存数据到JSON文件"""
    def __init__(self):
        self.file_ = open('douyin.json', 'w', encoding='utf-8')
        print('JSON文件已打开...')

    def process_item(self, item, spider):
        """item参数接受的就是爬虫器传递过来的item对象"""
        py_dict = dict(item)  # 把items对象转换成Python字典
        json_data = json.dumps(py_dict, ensure_ascii=False, indent=6) + ',\n'
        self.file_.write(json_data)
        print(f'JSON数据已写入: {py_dict["user_name"]}')
        return item

    def __del__(self):
        self.file_.close()
        print('JSON文件已关闭...')

class DouyinMongoDBPipeline:
    """保存数据到MongoDB"""
    collection_name = 'douyin_comments'

    def __init__(self, mongo_uri, mongo_db):
        self.mongo_uri = mongo_uri
        self.mongo_db = mongo_db

    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            mongo_uri=crawler.settings.get('MONGO_URI'),
            mongo_db=crawler.settings.get('MONGO_DATABASE', 'Douyin')
        )

    def open_spider(self, spider):
        self.client = pymongo.MongoClient(self.mongo_uri)
        self.db = self.client[self.mongo_db]
        print(f'MongoDB连接成功: {self.mongo_uri}/{self.mongo_db}')

    def close_spider(self, spider):
        self.client.close()
        print('MongoDB连接已关闭')

    def process_item(self, item, spider):
        data = dict(item)
        self.db[self.collection_name].insert_one(data)
        print(f'MongoDB数据已插入: {data["user_name"]}')
        return item

