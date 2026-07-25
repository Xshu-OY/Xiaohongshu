import scrapy
import random
from datetime import datetime
from Taobao.items import TaobaoItem


class TaobaoSpider(scrapy.Spider):
    """淘宝商品爬虫"""
    name = "taobao"
    allowed_domains = ["taobao.com", "tmall.com"]
    base_url = "https://s.taobao.com/search?q={}"
    categories = ["电脑", "手机", "衣服", "鞋子", "数码产品"]

    def __init__(self, category=None, keywords=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if keywords:
            self.categories = keywords.split(',')
        elif category:
            self.categories = [category]

    def start_requests(self):
        for category in self.categories:
            url = self.base_url.format(category)
            yield scrapy.Request(
                url,
                callback=self.parse,
                meta={"category": category},
                dont_filter=True,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Referer': 'https://www.taobao.com/',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                }
            )

    def parse(self, response):
        category = response.meta.get('category', '未知')
        self.logger.info(f"开始爬取类别：{category}")
        self.logger.info(f"响应状态码: {response.status}")
        self.logger.info(f"响应大小: {len(response.body)} bytes")

        # 检查是否是验证码页面
        if 'captcha' in response.text.lower() or '验证' in response.text:
            self.logger.warning("检测到验证码页面，尝试重新请求...")
            yield scrapy.Request(
                response.url,
                callback=self.parse,
                meta={"category": category},
                dont_filter=True,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                }
            )
            return

        # 打印页面标题用于调试
        title = response.css('title::text').get()
        self.logger.info(f"页面标题: {title}")

        # 使用多种选择器尝试解析
        items = []

        # 选择器1: 原始选择器
        products = response.css('.item.J_MouserOnverReq')
        self.logger.info(f"找到 {len(products)} 个商品 (选择器1)")

        if len(products) == 0:
            # 选择器2: 尝试其他常见选择器
            products = response.css('[class*="item"]')
            self.logger.info(f"找到 {len(products)} 个商品 (选择器2)")

        if len(products) == 0:
            # 选择器3: 直接查找商品列表容器
            products = response.css('.grid .item')
            self.logger.info(f"找到 {len(products)} 个商品 (选择器3)")

        for product in products:
            try:
                item = TaobaoItem()

                # 尝试多种方式提取商品名称
                item['name'] = product.css('.title a::text').get(default='').strip()
                if not item['name']:
                    item['name'] = product.css('a[title]::attr(title)').get(default='').strip()
                if not item['name']:
                    item['name'] = product.css('.J_ClickStat::text').get(default='').strip()

                # 提取商品链接
                item['url'] = product.css('.title a::attr(href)').get(default='')
                if not item['url']:
                    item['url'] = product.css('a[class*="J_ClickStat"]::attr(href)').get(default='')

                # 提取价格
                item['price'] = product.css('.price strong::text').get(default='').strip()
                if not item['price']:
                    item['price'] = product.css('.price::text').get(default='').strip()

                # 提取销量
                item['sales'] = product.css('.deal-cnt::text').get(default='').strip()
                if not item['sales']:
                    item['sales'] = product.css('.sale-num::text').get(default='').strip()

                # 提取位置
                item['location'] = product.css('.location::text').get(default='').strip()

                # 提取店铺名
                item['shop_name'] = product.css('.shopname a::text').get(default='').strip()
                if not item['shop_name']:
                    item['shop_name'] = product.css('.seller-name::text').get(default='').strip()

                item['crawl_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                if item['name'] and item['url']:
                    items.append(item)
                    self.logger.debug(f"提取商品: {item['name']}")

            except Exception as e:
                self.logger.error(f"解析商品失败: {e}")
                continue

        self.logger.info(f"成功提取 {len(items)} 个商品")

        for item in items:
            yield item

        # 翻页处理
        next_page = response.css('.J_next::attr(href)').get()
        if not next_page:
            next_page = response.css('a.next-page::attr(href)').get()
        if not next_page:
            next_page = response.css('.pager a.next::attr(href)').get()

        if next_page:
            if not next_page.startswith('http'):
                next_page = 'https:' + next_page if next_page.startswith('//') else 'https://s.taobao.com' + next_page
            self.logger.info(f"下一页: {next_page}")
            yield scrapy.Request(
                next_page,
                callback=self.parse,
                meta={'category': category},
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                }
            )

    def closed(self, reason):
        self.logger.info(f"爬虫关闭，原因: {reason}")