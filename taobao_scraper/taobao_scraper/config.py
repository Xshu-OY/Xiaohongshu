"""
全局配置 - 所有需要改的参数都在这里

⚠️ 用法:
- 大部分情况下, 你只需要改这个文件
- 敏感信息 (cookie) 可以用环境变量, 见下方说明
"""
import os
from pathlib import Path


class Settings:
    """集中管理所有配置, 避免散落在多个文件里"""

    # ============================================================
    # 🔥 MongoDB 配置 (必改!)
    # ============================================================
    # 完整 URI 示例:
    #   mongodb://user:password@127.0.0.1:27017
    #   mongodb+srv://user:password@cluster.mongodb.net
    # 默认本地无密码
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017")
    MONGO_DB = os.getenv("MONGO_DB", "taobao")
    MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "products")

    # ============================================================
    # 🔥 淘宝 Cookie 配置 (重要!)
    # ============================================================
    # 淘宝搜索需要登录态, 否则会被拦截到登录页
    #
    # 获取方式 (任选一种):
    # 1. 浏览器登录淘宝, F12 -> Network -> 任意请求 -> 复制 Cookie 头
    # 2. 用 Selenium + 用户数据目录持久化, 见 CHROME_USER_DATA_DIR
    # 3. 设置环境变量 TAOBAO_COOKIE
    #
    # 格式: "cna=xxx; t=xxx; _m_h5_tk=xxx; ..."
    TAOBAO_COOKIE = os.getenv("TAOBAO_COOKIE", "")

    # ============================================================
    # Selenium / Chrome 配置
    # ============================================================
    # 是否启用 Selenium 渲染 (淘宝 JS 动态加载, 强烈建议 True)
    SELENIUM_ENABLED = os.getenv("SELENIUM_ENABLED", "true").lower() == "true"
    SELENIUM_HEADLESS = os.getenv("SELENIUM_HEADLESS", "true").lower() == "true"
    SELENIUM_TIMEOUT = int(os.getenv("SELENIUM_TIMEOUT", "30"))

    # Chrome 用户数据目录 (用于持久化 cookie, 免去每次登录)
    # 留空则每次启动浏览器都要重新登录
    # Windows 示例: C:/Users/你的用户名/AppData/Local/Google/Chrome/User Data
    # macOS 示例: /Users/你的用户名/Library/Application Support/Google/Chrome
    # Linux 示例: /home/你的用户名/.config/google-chrome
    CHROME_USER_DATA_DIR = os.getenv("CHROME_USER_DATA_DIR",  r"C:\Users\18391\AppData\Local\Google\Chrome\User Data")

    # chromedriver 路径 (留空则用系统 PATH 里的)
    # 下载地址: https://chromedriver.chromium.org/downloads
    # 注意: 版本必须与本机 Chrome 浏览器匹配
    CHROMEDRIVER_PATH = os.getenv("CHROMEDRIVER_PATH", r"D:\tools\chromedriver.exe")

    # ============================================================
    # 代理池配置
    # ============================================================
    # 格式: ["http://user:pass@host:port", "http://host:port", ...]
    # 留空则不使用代理 (小规模可接受, 大规模会被封 IP)
    PROXY_LIST = [
        # "http://127.0.0.1:7890",  # Clash/SS 本地代理
        # "http://user:pass@proxy1.example.com:8080",
    ]
    # 启用代理
    USE_PROXY = bool([p for p in PROXY_LIST if p])

    # ============================================================
    # 爬虫行为配置
    # ============================================================
    # 并发请求数 (Selenium 渲染建议 1-2, 纯 HTTP 建议 8-16)
    CONCURRENT_REQUESTS = int(os.getenv("CONCURRENT_REQUESTS", "1"))
    # 下载延迟 (秒), 自动限速时会用这个作基础
    DOWNLOAD_DELAY = float(os.getenv("DOWNLOAD_DELAY", "5"))
    # 是否开启自动限速 (强烈建议开启, 防止被封)
    AUTOTHROTTLE_ENABLED = True
    # 重试次数
    RETRY_TIMES = 3
    # 状态码 200 但内容被风控时, 是否算成功
    # (False = 视为失败, 会重试)
    RESPECT_ROBOTS = False  # 淘宝的 robots 不让爬, 但实际上大家都不遵守

    # ============================================================
    # 断点续爬 (Scrapy 自带的 JOBDIR 机制)
    # ============================================================
    # 状态保存目录
    # 爬虫中断后, 把这个目录保留, 再次启动时加 -s JOBDIR=./jobdir/taobao 即可续爬
    JOB_DIR = str(Path(__file__).parent.parent / "data" / "jobdir")

    # ============================================================
    # 日志
    # ============================================================
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    # 日志文件 (留空只输出到控制台)
    LOG_FILE = os.getenv("LOG_FILE", "./data/crawler.log")  # 比如: "./data/crawler.log"


# 全局单例
settings = Settings()
