# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class DoubanItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    title = scrapy.Field()  # 电影标题
    director = scrapy.Field()  # 导演
    actor = scrapy.Field()  # 主演
    year = scrapy.Field()  # 上映年份
    region = scrapy.Field()  # 地区
    genre = scrapy.Field()  # 类型
    score = scrapy.Field()  # 评分
    people_num = scrapy.Field()  # 评价人数
    preview = scrapy.Field()  # 简介
