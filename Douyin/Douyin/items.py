# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class DouyinDataItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    user_name=scrapy.Field()
    user_account=scrapy.Field()
    comments_=scrapy.Field()
