# Scrapy settings for Douyin project
#
# For simplicity, this file contains only settings considered important or
# commonly used. You can find more settings consulting the documentation:
#
#     https://docs.scrapy.org/en/latest/topics/settings.html
#     https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
#     https://docs.scrapy.org/en/latest/topics/spider-middleware.html

from fake_useragent import FakeUserAgent


BOT_NAME = "Douyin"

SPIDER_MODULES = ["Douyin.spiders"]
NEWSPIDER_MODULE = "Douyin.spiders"

ADDONS = {}


# Crawl responsibly by identifying yourself (and your website) on the user-agent
#USER_AGENT = "Douyin (+http://www.yourdomain.com)"

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

# Concurrency and throttling settings
CONCURRENT_REQUESTS = 10
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1

# Disable cookies (enabled by default)
COOKIES_ENABLED = False

# Disable Telnet Console (enabled by default)
#TELNETCONSOLE_ENABLED = False

UA = FakeUserAgent().random

# Override the default request headers:
DEFAULT_REQUEST_HEADERS = {
    "User-Agent":UA,
    "Referer": "https://www.douyin.com/video/7618198127074195825",
    "Cookie":'enter_pc_once=1; UIFID_TEMP=d9c83d80110ac3c8e785b8c343d751a11fe18d1882e6e45bacc56136cf7b8ae9ae656b0eacd93f3fe2ee022cf97d37f7fa8e5df0ed4e6814e2db044fee584a75653b6b1ce039a50b66dfbd4675a43254826c5911f9aed7226c121b398207ece3852c94a3aa1cefd464b7c6f3fb4e594b; __ac_signature=_02B4Z6wo00f01eAGlXAAAIDCba4s-uKuLkHgJpHAABG9de; s_v_web_id=verify_mmvpgjjx_9xIQI0fm_vmGD_4o2L_8PxI_6jALvfKk3j1q; hevc_supported=true; dy_swidth=1536; dy_sheight=960; strategyABtestKey=%221773818035.86%22; passport_csrf_token=959db4e38675bf7ab959a82f64a8a233; passport_csrf_token_default=959db4e38675bf7ab959a82f64a8a233; fpk1=U2FsdGVkX19aLo7jLtNxqq3f/owmZKYy1RYMF7QMSuZh7rfisowKKQu/99ho/N1ZgANA4JW0vE6VzHiok5YBwg==; fpk2=d18e73137d21a5f9c90eef45302b8ff1; is_dash_user=1; UIFID=d9c83d80110ac3c8e785b8c343d751a11fe18d1882e6e45bacc56136cf7b8ae9ae656b0eacd93f3fe2ee022cf97d37f7ad5c5673eba8149070c1097278ca35bb61ac07b6baacad5012823d1c3b77eb900e4626f62ee7369db65fe8aa7cdd2761365603521fba22c1f96ba02c9f6de98946bce1cf4af2bd93bd22ee2196d06b3ba9cd8f15b61dae7b1dcecaa6fbb109a5230b6e9fde84b9b1851c05dbaab6d0847c81cb3b1dbb7841c77ef08ab4305c37c0e210652f10d86e5a9d63565fca28a0; bd_ticket_guard_client_web_domain=2; record_force_login=%7B%22timestamp%22%3A1773818035714%2C%22force_login_video%22%3A2%2C%22force_login_live%22%3A0%2C%22force_login_direct_video%22%3A2%7D; passport_mfa_token=CjcusMJ%2F0YQ91oqrU5XdlpxOnn%2B2J9ZZQDv2AFLm5cl4%2BEQ%2Fot6oPmRM9iChPrUpX74juep8WwcAGkoKPAAAAAAAAAAAAABQMohn%2BLQ%2Fozmb8Wec8dJ8b5NQqYFZls0zC4%2FmCSXGOUG75FqjHV72acsaC9AEUqrumRDEtYwOGPax0WwgAiIBA5UdFmo%3D; d_ticket=c6ee4c951b099ce43829213f937bf2a5606fc; passport_assist_user=CkGq_3Rxy-l6J8icd6uIld3XFATxKvE-CgYUXwRKeJDN-Z_kR0CCS5eGu4Km23RJ-VUlFh2ErsTGQopXJYVPQwB_oBpKCjwAAAAAAAAAAAAAUDKOE3n1s3JrIRn321nTekqutcscP8jPhll8EVjU3sDW7gZcRdlWjR-Th2bO0-8oBggQurWMDhiJr9ZUIAEiAQNEyjjE; n_mh=qQkWlaswlx5THSrIH0eqFK2mbO9sWhbV8KKt1iryWaQ; sid_guard=3ffde91d3e55b112e4c0a05ca9725a39%7C1773818069%7C5183999%7CSun%2C+17-May-2026+07%3A14%3A28+GMT; uid_tt=ba45c2a8f520b2ed3b9cec87e8c17a26; uid_tt_ss=ba45c2a8f520b2ed3b9cec87e8c17a26; sid_tt=3ffde91d3e55b112e4c0a05ca9725a39; sessionid=3ffde91d3e55b112e4c0a05ca9725a39; sessionid_ss=3ffde91d3e55b112e4c0a05ca9725a39; session_tlb_tag=sttt%7C12%7CP_3pHT5VsRLkwKBcqXJaOf________-6sKFPT6x5ZMQ9prD1M_s9ygX9brO1ps0QglA7qyabY5I%3D; is_staff_user=false; sid_ucp_v1=1.0.0-KDRhMTg3YzVkYTViOTVhMDc4NDhlMjI3ODFmMzA0OWM4NjQwNzJkN2EKIQjbhLChls2pBRDVoenNBhjvMSAMMP-E2bQGOAdA9AdIBBoCbGYiIDNmZmRlOTFkM2U1NWIxMTJlNGMwYTA1Y2E5NzI1YTM5; ssid_ucp_v1=1.0.0-KDRhMTg3YzVkYTViOTVhMDc4NDhlMjI3ODFmMzA0OWM4NjQwNzJkN2EKIQjbhLChls2pBRDVoenNBhjvMSAMMP-E2bQGOAdA9AdIBBoCbGYiIDNmZmRlOTFkM2U1NWIxMTJlNGMwYTA1Y2E5NzI1YTM5; _bd_ticket_crypt_cookie=a2cf8ee865510602bc183ca5a0e19032; __security_mc_1_s_sdk_sign_data_key_web_protect=9326df62-4430-ae8e; __security_mc_1_s_sdk_cert_key=b4a754fb-4848-b126; __security_mc_1_s_sdk_crypt_sdk=f4c4f269-48a6-a45c; __security_server_data_status=1; login_time=1773818068648; publish_badge_show_info=%220%2C0%2C0%2C1773818068981%22; SelfTabRedDotControl=%5B%7B%22id%22%3A%227477156602907199515%22%2C%22u%22%3A84%2C%22c%22%3A0%7D%5D; ttwid=1%7CsTpFbfcPdnusXgZcEV7THcMwjKS9FL7dZhqOo-99Hgc%7C1773818072%7C3cb51b540a4a2dc99a94c66c833f1d02d00b549730dd9ebb1c8676375b6e7cb2; stream_recommend_feed_params=%22%7B%5C%22cookie_enabled%5C%22%3Atrue%2C%5C%22screen_width%5C%22%3A1536%2C%5C%22screen_height%5C%22%3A960%2C%5C%22browser_online%5C%22%3Atrue%2C%5C%22cpu_core_num%5C%22%3A14%2C%5C%22device_memory%5C%22%3A8%2C%5C%22downlink%5C%22%3A10%2C%5C%22effective_type%5C%22%3A%5C%224g%5C%22%2C%5C%22round_trip_time%5C%22%3A50%7D%22; FOLLOW_LIVE_POINT_INFO=%22MS4wLjABAAAAKD_Uj1gA5CkekKDrN7ZVIu6jfYd0xxLGKDxCcvI5HA5EzVy6vGEexeyh0x6mij2k%2F1773849600000%2F0%2F0%2F1773819135970%22; FOLLOW_NUMBER_YELLOW_POINT_INFO=%22MS4wLjABAAAAKD_Uj1gA5CkekKDrN7ZVIu6jfYd0xxLGKDxCcvI5HA5EzVy6vGEexeyh0x6mij2k%2F1773849600000%2F0%2F1773818535970%2F0%22; bd_ticket_guard_client_data=eyJiZC10aWNrZXQtZ3VhcmQtdmVyc2lvbiI6MiwiYmQtdGlja2V0LWd1YXJkLWl0ZXJhdGlvbi12ZXJzaW9uIjoxLCJiZC10aWNrZXQtZ3VhcmQtcmVlLXB1YmxpYy1rZXkiOiJCRjF4cGNrUDBlOVI4R2o2QWgxOEp5ck9BZzJ2M20xZkR0OEJjWEszN2o5K1F5UmV5bzZTZWo5NE9WVHNDRnlLcUdvcDVKME1QVzA4NFhQdHhHOXI4VlE9IiwiYmQtdGlja2V0LWd1YXJkLXdlYi12ZXJzaW9uIjoyfQ%3D%3D; home_can_add_dy_2_desktop=%221%22; odin_tt=4923cb30d3fa330a4b7a2dc25077c35a63df9cb0904626e5ec9056c8187258651dbe223a566ca812f18cfb6f2e298921ae558b33903a234ba00d94231ffaf72c; biz_trace_id=b8b16e7c; download_guide=%222%2F20260318%2F0%22; volume_info=%7B%22isUserMute%22%3Atrue%2C%22isMute%22%3Atrue%2C%22volume%22%3A0.157%7D; sdk_source_info=7e276470716a68645a606960273f276364697660272927676c715a6d6069756077273f276364697660272927666d776a68605a607d71606b766c6a6b5a7666776c7571273f275e58272927666a6b766a69605a696c6061273f27636469766027292762696a6764695a7364776c6467696076273f275e582729277672715a646971273f2763646976602729277f6b5a666475273f2763646976602729276d6a6e5a6b6a716c273f2763646976602729276c6b6f5a7f6367273f27636469766027292771273f27373c3d31303236373d36323234272927676c715a75776a716a666a69273f2763646976602778; bit_env=X_X_I6quMsnQP1aK2OF7S3DamgzsMO4KV4n5IL208NP0Jn4M0y0wVU0pkUZ-6xwHoVE_XMgyCJ-G_HS8xXbSZlzxY1Mtvhnh8ezJ4WSIVLoUvbqzLSwk1OR6spBu89s3Z5ydds1NZ2V4WTyNTISokk3ZigMp0K-IzR25LUFsWE6ChreSJC3xHYF0bvDr9rPAl8DFoD75myIZ8-o_6RcbUBHEBWvbxH7-NRUaUpoZVjvikKE9F6yZOpmth3ol92Hzhg9W7bMCwBBCubGmp5s241mtMiKu5Up9t1kvNcQE8i77faRdI7pPS_46Ux0toEyxy_ZSWnJAmkNdNXcibHsWHktzjrDB1OLxSqzIkhfSfsqbQFfI1tv0mNXHZwWe80aN5TAkSyQ_3AfeJ_QoJV47DySeNruEe-DuNVjuumZCrBlZGcc7mRhiKWXOg8wPi0WzxxMIqeu26io4-ZxzT5Fm8khj1VRT6ZBl07_qUAdLNOn56dB7l-FvAl_kyd7YXE42x3C8iFFtxTxzgMrmMvgJZjhd_9LDss-3KzqXijBIsOM%3D; gulu_source_res=eyJwX2luIjoiZWQ4OTJkZTQxNGQ4NGI4MzgwNWEwYjA4MDY3MTA0MzU4MTFlNGFjOGQyYzEwZjAxMjZiMTJiYjAzYTEyZDlkNCJ9; passport_auth_mix_state=ung8gf87roy5te0voh79zysi1hmocbcp; bd_ticket_guard_client_data_v2=eyJyZWVfcHVibGljX2tleSI6IkJGMXhwY2tQMGU5UjhHajZBaDE4SnlyT0FnMnYzbTFmRHQ4QmNYSzM3ajkrUXlSZXlvNlNlajk0T1ZUc0NGeUtxR29wNUowTVBXMDg0WFB0eEc5cjhWUT0iLCJ0c19zaWduIjoidHMuMi43MWZlMTQ5ZTM3ZjZhZGQ5OTBkZjljYzc4ZjQzMjVkNWU3ZGExMWJjNWIyODk2ZjVjOGYyMzE3OTc5OTI2MWI5YzRmYmU4N2QyMzE5Y2YwNTMxODYyNGNlZGExNDkxMWNhNDA2ZGVkYmViZWRkYjJlMzBmY2U4ZDRmYTAyNTc1ZCIsInJlcV9jb250ZW50Ijoic2VjX3RzIiwicmVxX3NpZ24iOiI3eEJLWmxJZENtZmNaS3BOaXd5VWtzbTdVUkZqRjBqalpObU50WHp5T2dNPSIsInNlY190cyI6IiNiK0p4NU5maUswR0Q2SDJYSDg2UjhzeXVOcnhkeFFjVUhSMTB4Z3ljUTR3c1pETEk2bzZxeTFRYUxkRjMifQ%3D%3D; IsDouyinActive=true'
    # "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    # "Accept-Language": "en",
}

# Enable or disable spider middlewares
# See https://docs.scrapy.org/en/latest/topics/spider-middleware.html
SPIDER_MIDDLEWARES = {
   "Douyin.middlewares.DouyinDataSpiderMiddleware": 543,
}

# Enable or disable downloader middlewares
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
DOWNLOADER_MIDDLEWARES = {
   "Douyin.middlewares.DouyinDataDownloaderMiddleware": 543,
}

# Enable or disable extensions
# See https://docs.scrapy.org/en/latest/topics/extensions.html
#EXTENSIONS = {
#    "scrapy.extensions.telnet.TelnetConsole": None,
#}

# Configure item pipelines
# See https://docs.scrapy.org/en/latest/topics/item-pipeline.html
ITEM_PIPELINES = {
   "Douyin.pipelines.DouyinDataPipeline": 300,
   "Douyin.pipelines.DouyinMongoDBPipeline": 400,
}

# MongoDB配置
MONGO_URI = 'mongodb://localhost:27017/'  # MongoDB连接地址
MONGO_DATABASE = 'Douyin_data'  # 数据库名称



# Enable and configure the AutoThrottle extension (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/autothrottle.html
#AUTOTHROTTLE_ENABLED = True
# The initial download delay
#AUTOTHROTTLE_START_DELAY = 5
# The maximum download delay to be set in case of high latencies
#AUTOTHROTTLE_MAX_DELAY = 60
# The average number of requests Scrapy should be sending in parallel to
# each remote server
#AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
# Enable showing throttling stats for every response received:
#AUTOTHROTTLE_DEBUG = False

# Enable and configure HTTP caching (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html#httpcache-middleware-settings
#HTTPCACHE_ENABLED = True
#HTTPCACHE_EXPIRATION_SECS = 0
#HTTPCACHE_DIR = "httpcache"
#HTTPCACHE_IGNORE_HTTP_CODES = []
#HTTPCACHE_STORAGE = "scrapy.extensions.httpcache.FilesystemCacheStorage"

# Set settings whose default value is deprecated to a future-proof value
FEED_EXPORT_ENCODING = "utf-8"
