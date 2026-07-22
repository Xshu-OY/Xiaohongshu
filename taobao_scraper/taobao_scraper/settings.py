"""
Scrapy 配置 - 把 config.py 里的配置接入 Scrapy

⚠️ 一般不需要改这里, 改 config.py 即可
"""
from taobao_scraper.config import settings as cfg

BOT_NAME = "taobao_scraper"

SPIDER_MODULES = ["taobao_scraper.spiders"]
NEWSPIDER_MODULE = "taobao_scraper.spiders"

# ============================================================
# 并发与限流
# ============================================================
CONCURRENT_REQUESTS = cfg.CONCURRENT_REQUESTS
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = cfg.DOWNLOAD_DELAY

# 自动限速 (淘宝风控严, 必须开)
AUTOTHROTTLE_ENABLED = cfg.AUTOTHROTTLE_ENABLED
AUTOTHROTTLE_START_DELAY = 3
AUTOTHROTTLE_MAX_DELAY = 30
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
AUTOTHROTTLE_DEBUG = False

# ============================================================
# 重试
# ============================================================
RETRY_ENABLED = True
RETRY_TIMES = cfg.RETRY_TIMES
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# ============================================================
# 中间件 (顺序敏感!)
# ============================================================
DOWNLOADER_MIDDLEWARES = {
    "taobao_scraper.middlewares.RandomUserAgentMiddleware": 400,
    # 代理中间件 (有代理才启用)
    **(
        {
            "taobao_scraper.middlewares.ProxyPoolMiddleware": 410,
        }
        if cfg.USE_PROXY
        else {}
    ),
    # Selenium 中间件 (配置启用才加载)
    **(
        {
            "taobao_scraper.middlewares.SeleniumMiddleware": 500,
        }
        if cfg.SELENIUM_ENABLED
        else {}
    ),
}

# ============================================================
# Pipeline
# ============================================================
ITEM_PIPELINES = {
    "taobao_scraper.pipelines.DataCleaningPipeline": 100,
    "taobao_scraper.pipelines.MongoDBPipeline": 300,
}

# ============================================================
# 请求头伪装
# ============================================================
DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    # Cookie (如果手动配置了, 加在这里)
    **({"Cookie": cfg.TAOBAO_COOKIE} if cfg.TAOBAO_COOKIE else {}),
}

# ============================================================
# robots / cache
# ============================================================
ROBOTSTXT_OBEY = cfg.RESPECT_ROBOTS
HTTPCACHE_ENABLED = False  # 关缓存, 避免影响实时性
COOKIES_ENABLED = True
COOKIES_DEBUG = False
TELNETCONSOLE_ENABLED = False

# ============================================================
# 日志
# ============================================================
LOG_LEVEL = cfg.LOG_LEVEL
if cfg.LOG_FILE:
    LOG_FILE = cfg.LOG_FILE

# ============================================================
# 断点续爬
# ============================================================
# 在启动命令里加: -s JOBDIR=./data/jobdir/taobao
# 中断后用相同 JOBDIR 重新启动即可续爬
