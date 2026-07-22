"""
淘宝商品搜索爬虫

支持:
- 多关键词: -a keywords="手机,电脑,耳机"
- 多页: -a max_pages=100
- 排序方式: -a sort=default|sale-desc|price-asc|price-desc
- 断点续爬: -s JOBDIR=./jobdir/taobao
"""
import logging
import re
import urllib.parse
from datetime import datetime
from typing import Iterator

import scrapy
from scrapy.http import Request, Response

from taobao_scraper.items import TaobaoProductItem

logger = logging.getLogger(__name__)


class TaobaoSpider(scrapy.Spider):
    name = "taobao"
    allowed_domains = ["taobao.com", "s.taobao.com", "tmall.com"]

    # ============================================================
    # 自定义参数 (通过 -a 传入, 都有默认值)
    # ============================================================
    # 搜索关键词, 多个用逗号分隔, 默认 "手机"
    keywords = "手机"
    # 最大爬取页数 (淘宝每页 44 个商品, 100 页 = 4400 个)
    max_pages = 100
    # 排序方式: default=综合, sale-desc=销量, price-asc=价格升序, price-desc=价格降序
    sort = "default"

    # ============================================================
    # URL 模板
    # ============================================================
    # 淘宝 PC 搜索 URL
    SEARCH_URL = "https://s.taobao.com/search"

    # 淘宝搜索每页 44 个商品, 偏移量 = (page - 1) * 44
    PAGE_SIZE = 44

    custom_settings = {
        # 每个域名最多并发请求 (Selenium 渲染建议 1)
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
        # 自动限速
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 3,
        "AUTOTHROTTLE_MAX_DELAY": 30,
        "AUTOTHROTTLE_TARGET_CONCURRENCY": 1.0,
        "DOWNLOAD_DELAY": 5,
        # 重试
        "RETRY_ENABLED": True,
        "RETRY_TIMES": 3,
        "RETRY_HTTP_CODES": [500, 502, 503, 504, 408, 429],
    }

    def __init__(self, keywords=None, max_pages=None, sort=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if keywords:
            self.keywords = [k.strip() for k in keywords.split(",") if k.strip()]
        else:
            self.keywords = [self.keywords]
        if max_pages:
            self.max_pages = int(max_pages)
        if sort:
            self.sort = sort

        logger.info(
            f"🚀 爬虫初始化: keywords={self.keywords}, "
            f"max_pages={self.max_pages}, sort={self.sort}"
        )

    def start_requests(self) -> Iterator[Request]:
        """为每个关键词生成首页请求"""
        for keyword in self.keywords:
            for page in range(1, self.max_pages + 1):
                url = self._build_search_url(keyword, page)
                yield Request(
                    url=url,
                    callback=self.parse,
                    meta={"keyword": keyword, "page": page},
                    # 不要过滤掉 (断点续爬时可能重复请求)
                    dont_filter=False,
                )

    def _build_search_url(self, keyword: str, page: int) -> str:
        """构造淘宝搜索 URL"""
        params = {
            "q": keyword,
            "s": (page - 1) * self.PAGE_SIZE,  # 偏移量
        }
        if self.sort and self.sort != "default":
            params["sort"] = self.sort
        return f"{self.SEARCH_URL}?{urllib.parse.urlencode(params)}"

    def parse(self, response: Response):
        """解析搜索结果页"""
        keyword = response.meta["keyword"]
        page = response.meta["page"]

        # 检测是否被风控 / 出现登录 / 滑块
        if self._is_blocked(response):
            logger.warning(
                f"⚠️ 第 {page} 页 ({keyword}) 疑似被风控, 跳过"
            )
            return

        # 提取商品
        products = self._extract_products(response, keyword, page)
        logger.info(
            f"📦 第 {page} 页 ({keyword}) 提取到 {len(products)} 个商品"
        )
        for product in products:
            yield product

    # ============================================================
    # 核心解析逻辑
    # ============================================================
    def _extract_products(self, response: Response, keyword: str, page: int):
        """
        从搜索页提取商品列表

        淘宝的搜索结果页结构 (2024 年新版) 主要有这些:
        - 老的: div[data-nid] .item.J_MouserOnverReq
        - 新的: .Card--main, .Card--double, [class*="Card--"]
        - 备用: 解析 page_source 里的 JSON 块 (g_page_config)

        多种选择器兼容, 最大限度适应淘宝改版
        """
        items = []

        # 方案 1: 尝试从 page_config 解析 (最稳定, 数据全)
        items.extend(self._parse_from_page_config(response, keyword, page))

        if items:
            return items

        # 方案 2: 尝试从 DOM 解析 (Selenium 渲染后用这个)
        items.extend(self._parse_from_dom(response, keyword, page))

        if items:
            return items

        # 方案 3: 通用兜底, 各种可能的 class
        items.extend(self._parse_from_fallback(response, keyword, page))

        return items

    def _parse_from_page_config(self, response, keyword, page):
        """
        从 page_config 解析 (淘宝页面里嵌的 JSON)

        淘宝搜索结果页有个 g_page_config 变量, 里面是结构化的商品数据
        优点: 不依赖 DOM 结构, 淘宝改版后还能用
        """
        items = []
        # 在 HTML 中搜索 page_config
        match = re.search(
            r"g_page_config\s*=\s*(\{.+?\});",
            response.text,
            re.DOTALL,
        )
        if not match:
            match = re.search(
                r"g_page_config\s*=\s*(\{.+?\});",
                response.text,
                re.DOTALL,
            )

        if not match:
            return items

        try:
            import json
            config = json.loads(match.group(1))

            # 深度搜索 auctions 字段
            auctions = self._deep_find(config, "auctions") or []
            for rank, auction in enumerate(auctions, 1):
                item = self._build_item_from_auction(auction, keyword, page, rank)
                if item:
                    items.append(item)
        except Exception as e:
            logger.debug(f"page_config 解析失败: {e}")

        return items

    def _deep_find(self, obj, key, max_depth=10):
        """深度搜索字典中的指定 key"""
        if max_depth == 0:
            return None
        if isinstance(obj, dict):
            if key in obj:
                return obj[key]
            for v in obj.values():
                result = self._deep_find(v, key, max_depth - 1)
                if result is not None:
                    return result
        elif isinstance(obj, list):
            for v in obj:
                result = self._deep_find(v, key, max_depth - 1)
                if result is not None:
                    return result
        return None

    def _build_item_from_auction(self, auction: dict, keyword: str, page: int, rank: int):
        """从 auction 字典构造 Item"""
        try:
            nid = str(auction.get("nid") or auction.get("item_id") or "")
            if not nid:
                return None

            # 标题清洗: 去掉 <span class="H">xxx</span> 这种高亮
            title_raw = auction.get("raw_title") or auction.get("title") or ""
            title = re.sub(r"<[^>]+>", "", str(title_raw)).strip()

            # 价格
            price = auction.get("view_price") or auction.get("price")

            # 销量
            sales = auction.get("view_sales") or auction.get("sold") or "0"

            # 店铺
            shop_name = (
                auction.get("shop_title")
                or auction.get("shop_info", {}).get("title")
                if isinstance(auction.get("shop_info"), dict)
                else auction.get("shop_info")
                or ""
            )

            # 发货地
            location = auction.get("item_loc") or auction.get("location") or ""

            # 是否天猫
            is_tmall = bool(auction.get("shopcard", {}).get("isTmall")) if isinstance(
                auction.get("shopcard"), dict
            ) else "tmall" in str(auction.get("detail_url", ""))

            # 商品链接
            detail_url = auction.get("detail_url") or ""
            if detail_url and not detail_url.startswith("http"):
                detail_url = "https:" + detail_url if detail_url.startswith("//") else "https://" + detail_url
            if not detail_url:
                detail_url = f"https://item.taobao.com/item.htm?id={nid}"

            # 主图
            pic_url = auction.get("pic_url") or auction.get("img", "")
            if pic_url and not pic_url.startswith("http"):
                pic_url = "https:" + pic_url if pic_url.startswith("//") else ""

            item = TaobaoProductItem(
                nid=nid,
                title=title,
                price=None,  # 由 Pipeline 清洗
                price_raw=str(price) if price else "",
                sales=None,  # 由 Pipeline 清洗
                sales_raw=str(sales),
                shop_name=str(shop_name).strip(),
                location=str(location).strip(),
                product_url=detail_url,
                pic_url=pic_url,
                is_tmall=is_tmall,
                keyword=keyword,
                page=page,
                rank=rank,
                crawled_at=datetime.now(),
                crawl_date=datetime.now().strftime("%Y-%m-%d"),
                source="taobao_search",
            )
            return item
        except Exception as e:
            logger.debug(f"构造 Item 失败: {e}, auction={auction}")
            return None

    def _parse_from_dom(self, response, keyword, page):
        """从 DOM 解析 (依赖 Selenium 渲染)"""
        items = []

        # 多种可能的选择器, 兼容淘宝改版
        selectors = [
            # 新版淘宝
            "div[data-nid]",
            # 新版 card
            "[class*='Card--']",
            # 老版
            ".items .item.J_MouserOnverReq",
            # 备用
            ".tb-item",
        ]

        for selector in selectors:
            products = response.css(selector)
            if products:
                logger.debug(f"使用选择器: {selector}, 找到 {len(products)} 个")
                for rank, prod in enumerate(products, 1):
                    item = self._build_item_from_dom(prod, keyword, page, rank)
                    if item:
                        items.append(item)
                break

        return items

    def _build_item_from_dom(self, prod, keyword, page: int, rank: int):
        """从 DOM 节点构造 Item"""
        try:
            # nid
            nid = (
                prod.attrib.get("data-nid")
                or prod.css("[data-nid]::attr(data-nid)").get()
                or ""
            )
            if not nid:
                # 从详情链接里抽 id=
                href = prod.css("a::attr(href)").get() or ""
                id_match = re.search(r"[?&]id=(\d+)", href)
                if id_match:
                    nid = id_match.group(1)
            if not nid:
                return None

            # 标题
            title = (
                prod.css("[class*='title']::text").get()
                or prod.css(".title::text").get()
                or prod.css("a::attr(title)").get()
                or ""
            ).strip()
            title = re.sub(r"\s+", " ", title)

            # 价格
            price_raw = (
                prod.css("[class*='price']::text").get()
                or prod.css(".price::text").get()
                or ""
            ).strip()

            # 销量
            sales_raw = (
                prod.css("[class*='sales']::text").get()
                or prod.css(".sales::text").get()
                or prod.css("[class*='deal']::text").get()
                or ""
            ).strip()

            # 店铺
            shop_name = (
                prod.css("[class*='shop']::text").get()
                or prod.css(".shopname::text").get()
                or prod.css(".shop-name::text").get()
                or ""
            ).strip()

            # 地区
            location = (
                prod.css("[class*='location']::text").get()
                or prod.css(".location::text").get()
                or ""
            ).strip()

            # 链接
            href = prod.css("a::attr(href)").get() or ""
            if href and not href.startswith("http"):
                href = "https:" + href if href.startswith("//") else "https://" + href
            if not href:
                href = f"https://item.taobao.com/item.htm?id={nid}"

            # 主图
            pic_url = (
                prod.css("img::attr(data-src)").get()
                or prod.css("img::attr(src)").get()
                or ""
            )
            if pic_url and not pic_url.startswith("http"):
                pic_url = "https:" + pic_url if pic_url.startswith("//") else ""

            # 天猫标识
            is_tmall = bool(prod.css(".icon-tmall, [class*='tmall']"))

            return TaobaoProductItem(
                nid=str(nid),
                title=title,
                price=None,
                price_raw=price_raw,
                sales=None,
                sales_raw=sales_raw,
                shop_name=shop_name,
                location=location,
                product_url=href,
                pic_url=pic_url,
                is_tmall=is_tmall,
                keyword=keyword,
                page=page,
                rank=rank,
                crawled_at=datetime.now(),
                crawl_date=datetime.now().strftime("%Y-%m-%d"),
                source="taobao_search",
            )
        except Exception as e:
            logger.debug(f"DOM 解析失败: {e}")
            return None

    def _parse_from_fallback(self, response, keyword, page):
        """兜底解析: 任何看起来像商品卡片的东西都尝试一下"""
        # 这里不再实现更复杂的兜底, 业务上一般到不了这一层
        logger.debug(
            f"未匹配到任何商品结构. URL: {response.url}, "
            f"页面长度: {len(response.text)}"
        )
        return []

    def _is_blocked(self, response: Response) -> bool:
        """检测页面是否被风控 / 需要登录 / 滑块验证"""
        text = response.text
        # 关键标志
        block_keywords = [
            "请登录",  # 登录拦截
            "访问被拒绝",
            "slide",
            "验证码",
            "risk",
            "punish",
        ]
        if any(kw in text for kw in block_keywords):
            # 但是要排除正常商品描述里出现这些词
            if "请登录" in text and len(text) < 50000:
                return True
            if "访问被拒绝" in text:
                return True
            if "punish" in text.lower() or "/ascpc/" in text:
                return True
        return False
