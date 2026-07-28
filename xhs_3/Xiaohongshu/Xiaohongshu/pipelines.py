# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter

import json
from datetime import datetime

class XiaohongshuPipeline:
    def __init__(self):
        self.file = None
        self.count = 0

    def open_spider(self, spider):
        # 修改后每次运行会覆盖之前的xhs_data_xhs.jsonl。
        # 如果想每次运行追加数据而不是覆盖，把'w'改为'a'：
        # self.file = open(filename, 'a', encoding='utf-8')
        filename = f"xhs_data_{spider.name}.jsonl"
        self.file = open(filename, 'w', encoding='utf-8')

        # 以下这种写法会产生两份数据，一份是xhs_data_xhs.jsonl，一份是xhs_data_xhs_20230824152024.jsonl。
        # timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # filename = f"xhs_data_{spider.name}_{timestamp}.jsonl"
        # self.file = open(filename, 'w', encoding='utf-8')
        # spider.logger.info(f"打开输出文件: {filename}")


    def process_item(self, item, spider):
        if item:
            self.count += 1
            line = json.dumps(dict(item), ensure_ascii=False) + '\n'
            self.file.write(line)
            if self.count % 50 == 0:
                spider.logger.info(f"已处理 {self.count} 条数据")
        return item

    def close_spider(self, spider):
        if self.file:
            self.file.close()
        spider.logger.info(f"爬取完成！共处理 {self.count} 条数据")
