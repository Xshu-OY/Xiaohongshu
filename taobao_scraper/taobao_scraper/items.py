"""
Item 定义 - 定义爬取的数据结构

对应 MongoDB 集合: taobao_products
"""
import scrapy


class TaobaoProductItem(scrapy.Item):
    """淘宝商品 Item"""

    # ========== 核心业务字段 ==========
    # 商品唯一标识（淘宝 nid），用于去重 / 断点续爬
    nid = scrapy.Field()
    # 商品名称
    title = scrapy.Field()
    # 商品价格（元）
    price = scrapy.Field()
    # 原始价格字符串（保留"199.00-299.00"这种区间价）
    price_raw = scrapy.Field()
    # 已卖出数量
    sales = scrapy.Field()
    # 原始销量字符串（如"100+人付款"）
    sales_raw = scrapy.Field()
    # 店铺名称
    shop_name = scrapy.Field()
    # 发货地址
    location = scrapy.Field()
    # 商品详情链接
    product_url = scrapy.Field()
    # 商品主图（可选）
    pic_url = scrapy.Field()
    # 是否天猫店
    is_tmall = scrapy.Field()

    # ========== 搜索上下文字段 ==========
    # 搜索关键词（用于回溯这个商品是从哪个搜索词来的）
    keyword = scrapy.Field()
    # 搜索页码
    page = scrapy.Field()
    # 商品在搜索结果中的排序位置
    rank = scrapy.Field()

    # ========== 元数据 ==========
    # 爬取时间
    crawled_at = scrapy.Field()
    # 搜索快照日期（YYYY-MM-DD）
    crawl_date = scrapy.Field()
    # 数据来源标识
    source = scrapy.Field()
