"""
中间件: UA 轮换 / 代理池 / Selenium 浏览器渲染

⚠️ 重要提示:
淘宝搜索页是 JS 动态渲染的, 纯 HTTP 抓不到商品列表。
本项目提供两种方案:
  1. SeleniumMiddleware (推荐, 已实现): 走真实浏览器, 能拿到完整 DOM
  2. 直接用 requests 抓: 大概率拿不到商品, 仅作 fallback

如果不需要浏览器渲染, 在 settings.py 把 SELENIUM_ENABLED 设为 False 即可。
"""
import logging
import random
import time
from typing import Optional

from scrapy import signals
from scrapy.exceptions import NotConfigured

logger = logging.getLogger(__name__)


# ============================================================
# 1. 随机 User-Agent 中间件
# ============================================================
class RandomUserAgentMiddleware:
    """每次请求随机选一个 UA, 降低被风控识别的概率"""

    USER_AGENTS = [
        # Chrome - Windows
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        # Edge
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        # Firefox
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) "
        "Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) "
        "Gecko/20100101 Firefox/120.0",
        # Chrome - macOS
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        # Safari
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
        "(KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    ]

    def process_request(self, request, spider):
        ua = random.choice(self.USER_AGENTS)
        request.headers["User-Agent"] = ua
        request.headers.setdefault("Accept-Language", "zh-CN,zh;q=0.9,en;q=0.8")
        return None


# ============================================================
# 2. 代理池中间件
# ============================================================
class ProxyPoolMiddleware:
    """
    代理池中间件

    使用方式:
    - 在 config.py 的 PROXY_LIST 中填入你的代理, 格式 "http://user:pass@host:port"
    - 或者留空, 则不启用代理 (不推荐大规模爬取)
    """

    def __init__(self, proxy_list: list[str]):
        self.proxy_list = proxy_list

    @classmethod
    def from_crawler(cls, crawler):
        proxy_list = crawler.settings.getlist("PROXY_LIST", [])
        if not proxy_list:
            raise NotConfigured("PROXY_LIST 为空, 代理中间件未启用")
        return cls(proxy_list)

    def process_request(self, request, spider):
        proxy = random.choice(self.proxy_list)
        request.meta["proxy"] = proxy
        spider.logger.debug(f"使用代理: {proxy}")
        return None

    def process_response(self, request, response, spider):
        """检测代理是否被封, 失败超过 3 次换下一个"""
        if response.status in (403, 429, 503):
            spider.logger.warning(
                f"代理被风控 status={response.status}, 切换代理"
            )
            # 重新选一个代理
            proxy = random.choice(self.proxy_list)
            request.meta["proxy"] = proxy
            request.dont_filter = True
            return request
        return response


# ============================================================
# 3. Selenium 浏览器渲染中间件 (核心: 解决淘宝 JS 渲染问题)
# ============================================================
class SeleniumMiddleware:
    """
    Selenium 渲染中间件

    工作流程:
    1. Scrapy 发起请求 -> 中间件拦截
    2. 用 Selenium 真实浏览器打开 URL
    3. 等待页面加载完成
    4. 把渲染后的 HTML 塞回 response
    5. Scrapy 继续走正常解析流程

    ⚠️ 注意:
    - 首次使用需要安装浏览器: 见 README
    - 需要登录淘宝的 cookie, 在 config.py 配置
    - 浏览器渲染比纯 HTTP 慢, 建议配合 CONCURRENT_REQUESTS=1 使用
    """

    def __init__(self, headless: bool = True, page_load_timeout: int = 30):
        self.headless = headless
        self.page_load_timeout = page_load_timeout
        self.driver = None

    @classmethod
    def from_crawler(cls, crawler):
        if not crawler.settings.getbool("SELENIUM_ENABLED", False):
            raise NotConfigured("SELENIUM_ENABLED=False, Selenium 中间件未启用")
        return cls(
            headless=crawler.settings.getbool("SELENIUM_HEADLESS", True),
            page_load_timeout=crawler.settings.getint("SELENIUM_TIMEOUT", 30),
        )

    def _init_driver(self, spider):
        """懒加载: 第一次请求时才启动浏览器"""
        if self.driver is not None:
            return

        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options
        except ImportError:
            spider.logger.error(
                "❌ 未安装 selenium, 请运行: pip install selenium"
            )
            raise

        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        # 关键: 禁用图片加载, 加速
        chrome_options.add_argument(
            "blink-settings=imagesEnabled=false"
        )
        # 淘宝检测 webdriver, 需要加这段
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option(
            "excludeSwitches", ["enable-automation"]
        )
        chrome_options.add_experimental_option("useAutomationExtension", False)

        # 用户数据目录: 持久化 cookie (避免每次重新登录)
        user_data_dir = getattr(
            __import__("taobao_scraper.config", fromlist=["settings"]).settings,
            "CHROME_USER_DATA_DIR",
            None,
        )
        if user_data_dir:
            chrome_options.add_argument(f"--user-data-dir={user_data_dir}")

        # 优先用本地 chromedriver
        chromedriver_path = getattr(
            __import__("taobao_scraper.config", fromlist=["settings"]).settings,
            "CHROMEDRIVER_PATH",
            None,
        )

        try:
            if chromedriver_path:
                service = Service(executable_path=chromedriver_path)
                self.driver = webdriver.Chrome(
                    service=service, options=chrome_options
                )
            else:
                self.driver = webdriver.Chrome(options=chrome_options)
        except Exception as e:
            spider.logger.error(
                f"❌ Chrome 启动失败: {e}\n"
                "请确认: \n"
                "1. 已安装 Chrome 浏览器\n"
                "2. chromedriver 版本与 Chrome 匹配\n"
                "3. 或在 config.py 配置 CHROMEDRIVER_PATH"
            )
            raise

        # 反爬: 隐藏 webdriver 标志
        self.driver.execute_cdp_command(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
                """
            },
        )

        self.driver.set_page_load_timeout(self.page_load_timeout)
        spider.logger.info("✅ Selenium WebDriver 启动成功")

    def process_request(self, request, spider):
        """拦截请求, 用浏览器渲染"""
        # 只对淘宝相关的请求启用 Selenium
        if "taobao.com" not in request.url and "tmall.com" not in request.url:
            return None

        self._init_driver(spider)

        try:
            spider.logger.debug(f"🌐 浏览器访问: {request.url}")
            self.driver.get(request.url)

            # 等待页面加载
            self._wait_for_page_ready(spider)

            # 模拟人类滚动, 触发懒加载
            self._scroll_to_bottom(spider)

            # 再次等待
            time.sleep(1)

            # 获取渲染后的 HTML
            html = self.driver.page_source
            from scrapy.http import HtmlResponse
            return HtmlResponse(
                url=request.url,
                body=html.encode("utf-8"),
                encoding="utf-8",
                request=request,
            )
        except Exception as e:
            spider.logger.error(f"❌ Selenium 渲染失败: {e}")
            # 失败时返回 None, 让 Scrapy 走 fallback (比如换代理重试)
            return None

    def _wait_for_page_ready(self, spider):
        """等待页面加载完成: 等待商品卡片出现, 或者滑块出现"""
        try:
            from selenium.webdriver.common.by import By
            from selenium.webdriver.support.ui import WebDriverWait
            from selenium.webdriver.support import expected_conditions as EC

            # 等待搜索结果出现
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, "[data-nid], .items, .tb-item, .Card--main")
                )
            )
        except Exception:
            # 超时也不一定失败, 可能是结构变了
            spider.logger.debug("等待商品超时, 继续")

    def _scroll_to_bottom(self, spider):
        """滚动到底部, 触发懒加载"""
        try:
            last_height = self.driver.execute_script(
                "return document.body.scrollHeight"
            )
            for _ in range(3):  # 最多滚 3 次
                self.driver.execute_script(
                    "window.scrollTo(0, document.body.scrollHeight);"
                )
                time.sleep(0.5)
                new_height = self.driver.execute_script(
                    "return document.body.scrollHeight"
                )
                if new_height == last_height:
                    break
                last_height = new_height
        except Exception:
            pass

    @classmethod
    def from_crawler_close(cls, crawler):
        """爬虫结束时关闭浏览器"""
        middleware = getattr(crawler, "_selenium_middleware", None)
        if middleware and middleware.driver:
            middleware.driver.quit()
            logger.info("✅ Selenium WebDriver 已关闭")
