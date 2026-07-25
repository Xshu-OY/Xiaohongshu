# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class TaobaoItem(scrapy.Item):
    # define the fields for your item here like:
    name = scrapy.Field()  # 商品名称
    price = scrapy.Field()  # 商品价格
    location = scrapy.Field()  # 发货地点
    shop_name = scrapy.Field()  # 商家名称
    sales = scrapy.Field()  # 付款人数
    url = scrapy.Field()  # 商品链接
    crawl_time = scrapy.Field()  # 爬取时间
