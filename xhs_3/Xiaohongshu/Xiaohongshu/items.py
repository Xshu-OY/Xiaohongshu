# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class XiaohongshuItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    id = scrapy.Field()
    model_type = scrapy.Field()
    title = scrapy.Field()
    xsec_token = scrapy.Field()
    type = scrapy.Field()
    avatar = scrapy.Field()
    nickname = scrapy.Field()
    user_id = scrapy.Field()
    comment_count = scrapy.Field()
    like_count = scrapy.Field()
    collect_count = scrapy.Field()
    share_count = scrapy.Field()
    publish_time = scrapy.Field()
    img_list = scrapy.Field()
    cover_url = scrapy.Field()
    source_url = scrapy.Field()
    content = scrapy.Field()
