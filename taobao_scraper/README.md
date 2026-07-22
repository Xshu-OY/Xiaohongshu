# 淘宝商品爬虫 (Scrapy + MongoDB + Selenium)

> 根据输入的关键词,在淘宝网站自动爬取上万条商品数据,支持断点续爬,数据持久化到 MongoDB。

---

## 📑 目录

- [✨ 核心功能](#-核心功能)
- [📂 项目结构](#-项目结构)
- [🚀 快速开始](#-快速开始)
- [⚙️ 配置说明(需要修改的地方)](#️-配置说明需要修改的地方)
- [🎬 启动爬虫](#-启动爬虫)
- [🔄 断点续爬](#-断点续爬)
- [📊 数据查询](#-数据查询)
- [🛡️ 反爬虫策略](#️-反爬虫策略)
- [⚠️ 重要注意事项](#️-重要注意事项)

---

## ✨ 核心功能

| 功能 | 说明 |
|------|------|
| 🔍 **关键词搜索** | 支持单/多关键词,逗号分隔 |
| 📄 **多页爬取** | 默认每关键词 100 页 = 4400 个商品,1 万+条只需 3 个关键词 |
| 📦 **完整字段** | 商品名/价格/销量/店铺/发货地/链接 等 6+ 字段 |
| 💾 **MongoDB 存储** | 写入即去重,支持 upsert |
| 🔄 **断点续爬** | Scrapy JOBDIR + MongoDB upsert 双重保险,断电断网都不怕 |
| 🌐 **Selenium 渲染** | 解决淘宝 JS 动态加载,绕过风控 |
| 🛡️ **反爬虫** | UA 轮换 / 代理池 / 限流 / 登录态持久化 |
| 📊 **数据工具** | 自带 MongoDB 统计/查询/导出脚本 |

---

## 📂 项目结构

```
taobao_scraper/
├── run.py                          # 启动入口 (推荐)
├── requirements.txt                # 依赖清单
├── .env.example                    # 环境变量示例
├── README.md                       # 本文档
│
├── taobao_scraper/                 # Scrapy 项目
│   ├── __init__.py
│   ├── config.py                   # 🔥 全局配置 (你要改这个!)
│   ├── settings.py                 # Scrapy 框架配置
│   ├── items.py                    # 数据字段定义
│   ├── pipelines.py                # 数据清洗 + MongoDB 写入
│   ├── middlewares.py              # UA/代理/Selenium 中间件
│   │
│   ├── spiders/
│   │   └── taobao.py               # 淘宝搜索爬虫主逻辑
│   │
│   └── utils/
│       └── mongo_helper.py         # MongoDB 数据查询工具
│
└── data/                           # 运行时数据 (自动创建)
    ├── jobdir/                     # 断点续爬状态
    └── crawler.log                 # 日志 (如果启用)
```

---

## 🚀 快速开始

### Step 1: 安装 Python 依赖

```bash
cd taobao_scraper
pip install -r requirements.txt
```

### Step 2: 安装 MongoDB

**macOS:**
```bash
brew install mongodb-community
brew services start mongodb-community
```

**Ubuntu:**
```bash
sudo apt-get install mongodb
sudo systemctl start mongodb
```

**Windows:** [下载安装包](https://www.mongodb.com/try/download/community)

**Docker (最省事):**
```bash
docker run -d --name mongodb -p 27017:27017 mongo:7
```

### Step 3: 安装 Chrome + chromedriver

淘宝搜索页是 JS 动态渲染的,**必须**用浏览器渲染。

1. **安装 Chrome 浏览器** (如果已有可跳过)
   - 下载: https://www.google.com/chrome/

2. **下载 chromedriver** (版本必须与 Chrome 主版本号一致)
   - 下载: http://chromedriver.storage.googleapis.com/index.html
   - 或: https://googlechromelabs.github.io/chrome-for-testing/
   - 验证版本: 打开 Chrome 看 `设置 -> 关于 Chrome`, 假设是 `120.0.6099.x`, 就下载 `120.x` 的 chromedriver

3. **配置 chromedriver 路径** (二选一)
   - 放到系统 PATH 里 (推荐)
   - 或者在 `config.py` 里设置 `CHROMEDRIVER_PATH`

### Step 4: 登录淘宝 (一次性, 持久化 cookie)

**方法 A: 用 Chrome 用户数据目录 (推荐)**

首次手动登录一次,以后就不用再登录了。

1. 找到你系统的 Chrome 用户数据目录:
   - **Windows**: `C:\Users\<用户名>\AppData\Local\Google\Chrome\User Data`
   - **macOS**: `/Users/<用户名>/Library/Application Support/Google/Chrome`
   - **Linux**: `/home/<用户名>/.config/google-chrome`

2. ⚠️ **先完全关闭所有 Chrome 窗口** (不然会冲突)

3. 在 `config.py` 里填上 `CHROME_USER_DATA_DIR`:
   ```python
   CHROME_USER_DATA_DIR = "/Users/xxx/Library/Application Support/Google/Chrome"
   ```

4. 第一次启动爬虫时,先手动用这个目录登录一次淘宝 (爬虫会在浏览器里扫码登录),登录成功之后 cookie 就持久化在用户数据目录里了。

**方法 B: 手动复制 Cookie**

1. 浏览器登录淘宝
2. F12 打开开发者工具 -> Network -> 任意请求 -> 复制 `Cookie` 请求头的值
3. 在 `config.py` 里填上 `TAOBAO_COOKIE`:
   ```python
   TAOBAO_COOKIE = "cna=xxx; t=xxx; _m_h5_tk=xxx; enc=xxx; ..."
   ```

⚠️ Cookie 会过期 (一般几小时到几天),需要定期重新复制。**方法 A 体验更好**。

### Step 5: 启动爬虫 🎉

```bash
# 默认: 搜索 "手机", 100 页 (~4400 个商品)
python run.py

# 自定义关键词
python run.py --keywords "蓝牙耳机"

# 多个关键词 (注意引号,逗号不能有空格)
python run.py --keywords "手机,电脑,耳机" --max-pages 100

# 按销量排序
python run.py --keywords "运动鞋" --max-pages 50 --sort sale-desc
```

---

## ⚙️ 配置说明(需要修改的地方)

所有需要修改的参数都在 **`taobao_scraper/config.py`** 一个文件里,集中管理。

### 🔥 必改项 (不改跑不起来)

| 参数 | 位置 | 说明 | 示例 |
|------|------|------|------|
| `MONGO_URI` | `config.py` | MongoDB 连接地址 | `mongodb://127.0.0.1:27017` |
| `CHROME_USER_DATA_DIR` | `config.py` | Chrome 用户数据目录 (登录持久化) | `/Users/xxx/Library/Application Support/Google/Chrome` |
| `CHROMEDRIVER_PATH` | `config.py` | chromedriver 路径 (如果没在 PATH 里) | `/usr/local/bin/chromedriver` |

### 🔥 强烈建议改

| 参数 | 位置 | 说明 | 默认值 | 建议值 |
|------|------|------|--------|--------|
| `TAOBAO_COOKIE` | `config.py` | 淘宝 Cookie (不用方法 A 时用) | `""` | 从浏览器复制 |
| `PROXY_LIST` | `config.py` | 代理池 (大规模爬必加) | `[]` | 见下方 |
| `CONCURRENT_REQUESTS` | `config.py` | 并发数 | `1` | Selenium 建议 1-2,纯 HTTP 8-16 |
| `DOWNLOAD_DELAY` | `config.py` | 下载间隔(秒) | `5` | 大规模建议 8-15 |

### 🟡 进阶调优 (跑得多了再改)

| 参数 | 位置 | 说明 |
|------|------|------|
| `SELENIUM_HEADLESS` | `config.py` | 无头模式 (调试时设 False 可以看到浏览器) |
| `SELENIUM_TIMEOUT` | `config.py` | 页面加载超时时间 |
| `AUTOTHROTTLE_START_DELAY` | `settings.py` | 自动限速初始延迟 |
| `RETRY_TIMES` | `config.py` | 失败重试次数 |

### 配置代理池示例

```python
# config.py
PROXY_LIST = [
    "http://127.0.0.1:7890",                              # 本地代理 (Clash/SS)
    "http://user:pass@proxy1.example.com:8080",            # 付费代理
    "http://user:pass@proxy2.example.com:8080",
]
USE_PROXY = True  # 设了 PROXY_LIST 就会自动启用
```

---

## 🎬 启动爬虫

### 启动方式

#### 方式 1: 用 `run.py` 启动 (推荐)

```bash
# 基础
python run.py

# 完整参数
python run.py \
  --keywords "手机,电脑,耳机" \
  --max-pages 100 \
  --sort sale-desc
```

**`run.py` 完整参数:**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--keywords` | 搜索关键词,逗号分隔 | `手机` |
| `--max-pages` | 每个关键词最大页数 (1 页 = 44 个商品) | `100` |
| `--sort` | 排序: `default`/`sale-desc`/`price-asc`/`price-desc` | `default` |
| `--resume` | 断点续爬模式 | `False` |
| `--fresh` | 清空旧状态,从头开始 | `False` |

#### 方式 2: 直接用 scrapy 命令

```bash
cd taobao_scraper
scrapy crawl taobao -a keywords="手机,电脑" -a max_pages=100 -s JOBDIR=../data/jobdir/taobao
```

### 预期输出

```
🚀 启动爬虫: ['scrapy', 'crawl', 'taobao', '-a', 'keywords=手机,电脑,耳机', ...]

2024-01-15 10:00:00 [scrapy.utils.log] INFO: Scrapy 2.11.0 started
2024-01-15 10:00:01 [taobao] INFO: 🚀 爬虫初始化: keywords=['手机', '电脑', '耳机'], max_pages=100
2024-01-15 10:00:01 [taobao] INFO: ✅ MongoDB 连接成功: taobao.products
2024-01-15 10:00:02 [taobao] INFO: ✅ Selenium WebDriver 启动成功
2024-01-15 10:00:10 [taobao] INFO: 📦 第 1 页 (手机) 提取到 44 个商品
2024-01-15 10:00:15 [taobao] INFO: 📦 第 2 页 (手机) 提取到 44 个商品
...
2024-01-15 12:30:00 [taobao] INFO: 📊 Pipeline 统计: {'inserted': 13200, 'updated': 0, 'skipped': 0, 'failed': 0}
```

---

## 🔄 断点续爬

这个项目用了**两层断点续爬机制**, 任何一层都能独立工作:

### 第一层: Scrapy `JOBDIR` (请求级别)

Scrapy 会把已经发出去 / 已经回来的请求持久化到 `JOBDIR` 目录。**断点续爬时,这些请求不会重新发**。

- 状态目录: `data/jobdir/taobao/`
- 中断后,只要 `-s JOBDIR=./data/jobdir/taobao` 还在,重新启动就会跳过已完成请求

### 第二层: MongoDB `upsert` (数据级别)

即使请求重发了,写入 MongoDB 时用 `nid` 唯一索引做 upsert:
- **新商品** -> 插入
- **已存在** -> 跳过 (不会重复插入)

### 怎么用断点续爬?

**场景 1: 网络抖动 / 手动 Ctrl+C**

```bash
# 第一次跑
python run.py --keywords "手机" --max-pages 100
# ...跑到一半 Ctrl+C ...

# 再次启动, 加 --resume (run.py 会自动用 JOBDIR)
python run.py --keywords "手机" --max-pages 100 --resume
```

**场景 2: 跑了几小时,想从某个关键词从头来**

```bash
# 清空状态, 重新开始
python run.py --keywords "手机" --max-pages 100 --fresh
```

**场景 3: 服务器断电重启**

只要 `data/jobdir/` 目录还在,重新跑 `python run.py --resume` 即可。

⚠️ **重要**:
- 不要删除 `data/jobdir/taobao/` 目录,除非你想重头开始
- 切换关键词时,旧的 `data/jobdir/taobao/` 状态还在,新关键词不会受影响 (因为请求 URL 不同)

---

## 📊 数据查询

爬完数据后,可以用项目自带的工具查询 / 导出:

### 显示统计

```bash
python -m taobao_scraper.utils.mongo_helper --stats
```

输出:
```
============================================================
📊 MongoDB 统计: taobao.products
============================================================
  总商品数: 13200

  按搜索关键词:
    - 手机: 4400 条
    - 电脑: 4400 条
    - 耳机: 4400 条

  按爬取日期:
    - 2024-01-15: 13200 条

  Top 10 店铺:
    - 某品牌旗舰店: 50 条
    ...
```

### 查询某个关键词的商品

```bash
python -m taobao_scraper.utils.mongo_helper --keyword "手机" --limit 5
```

### 导出为 JSON

```bash
python -m taobao_scraper.utils.mongo_helper --export products.json --keyword "手机"
```

### 导出为 CSV

```bash
python -m taobao_scraper.utils.mongo_helper --export-csv products.csv --keyword "手机"
```

### 直接用 MongoDB 客户端

```javascript
// mongosh
use taobao
db.products.find({ keyword: "手机" }).limit(5).pretty()

// 按价格排序
db.products.find({ keyword: "手机" }).sort({ price: 1 }).limit(10)

// 统计各价格段
db.products.aggregate([
  { $match: { keyword: "手机" } },
  { $bucket: {
      groupBy: "$price",
      boundaries: [0, 100, 500, 1000, 5000, 10000],
      default: "其他",
      output: { count: { $sum: 1 } }
  }}
])
```

---

## 🛡️ 反爬虫策略

### 本项目已实现的反爬措施

| 措施 | 实现位置 | 说明 |
|------|----------|------|
| **UA 轮换** | `middlewares.py` 每次请求随机 UA | 8 种主流浏览器 UA |
| **代理池** | `middlewares.py` + `config.PROXY_LIST` | 自动剔除失败代理 |
| **登录态持久化** | `CHROME_USER_DATA_DIR` | 避免每次重新登录 |
| **Selenium 渲染** | `SeleniumMiddleware` | 走真实浏览器,绕过 JS 校验 |
| **webdriver 隐藏** | `SeleniumMiddleware` | 隐藏 `navigator.webdriver` 标志 |
| **请求限流** | Scrapy `AUTOTHROTTLE` | 自动根据响应时间调整 |
| **下载延迟** | `DOWNLOAD_DELAY=5` | 每次请求间隔 5 秒 |
| **失败重试** | Scrapy `RETRY` | 最多重试 3 次 |
| **风控检测** | `_is_blocked()` | 检测到滑块/登录/验证码自动跳过 |

### 大规模爬取建议

如果你要爬 1 万+条:

1. **加代理池** (必备) - 否则几百个请求就会被封 IP
   ```python
   PROXY_LIST = [
       "http://user:pass@proxy1.com:8080",
       # ... 越多越好
   ]
   ```

2. **降低并发** - Selenium 渲染下,`CONCURRENT_REQUESTS=1` 最稳

3. **拉长延迟** - `DOWNLOAD_DELAY=8` 或更高

4. **分时段** - 凌晨跑数据更稳,白天风控严

5. **准备多个淘宝账号** - 不同账号的 cookie 混用

---

## ⚠️ 重要注意事项

### 法律合规 ⚖️

1. **遵守 robots.txt**: 淘宝的 robots.txt 实际上禁止爬取,本项目默认 `ROBOTSTXT_OBEY=False`
2. **只采集公开数据**: 不要爬取登录后才能看到的私密数据
3. **遵守频率限制**: 不要给淘宝服务器造成过大压力
4. **数据用途**: 采集到的数据仅供学习研究,不要用于商业转售
5. **淘宝的服务条款**: 大量爬取可能违反淘宝的用户协议,需自行评估风险

### 技术坑点 🕳️

1. **chromedriver 版本必须和 Chrome 主版本一致**,否则启动报错
   - 报错信息: `session not created: This version of ChromeDriver only supports Chrome version XX`
   - 解决: 重新下载匹配版本的 chromedriver

2. **淘宝风控升级很快**: 选择器 (`_parse_from_dom`) 里的 class 名字 (`Card--main` 等) 随时可能改,被改了就用 `_parse_from_page_config` 方案 (从 g_page_config JSON 解析, 抗改版)

3. **Selenium 模式比较慢**: 每页 5-10 秒, 100 页 = 10-15 分钟。如果不用 Selenium,把 `SELENIUM_ENABLED=false`,但大概率拿不到商品数据

4. **断点续爬依赖 `data/jobdir/` 目录**: 不要把这个目录放到 `tmp` 或云盘同步目录里

5. **MongoDB 索引**: 第一次启动会自动建索引 (`nid` 唯一索引, `keyword` 普通索引)。如果数据量特别大 (>千万),建议给 `crawled_at` 也加索引

6. **时区问题**: MongoDB 存的是 UTC 时间,如果需要北京时间,在客户端查询时手动 +8 小时

### 性能参考

| 配置 | 速度 | 反风控 |
|------|------|--------|
| Selenium + 无头 + 1 并发 + 5s 延迟 | 100 页/20 分钟 | 强 |
| Selenium + 无头 + 1 并发 + 10s 延迟 + 代理 | 100 页/35 分钟 | 很强 |
| 纯 HTTP + 8 并发 + 1s 延迟 + 代理 + sign 签名 | 100 页/2 分钟 | 中(可能拿不到数据) |

---

## 🆘 常见问题

### Q1: 启动报错 `selenium.common.exceptions.WebDriverException: Message: 'chromedriver' executable needs to be in PATH`

**A:** 没装 chromedriver,或者没在 PATH 里。两种解决:
1. 把 chromedriver 放到 `/usr/local/bin/` (或系统 PATH 任一目录)
2. 在 `config.py` 设置 `CHROMEDRIVER_PATH = "/path/to/chromedriver"`

### Q2: 启动报错 `MongoDB connection refused`

**A:** MongoDB 没启动。检查:
```bash
# macOS
brew services list | grep mongodb
brew services start mongodb-community

# Linux
sudo systemctl status mongodb
sudo systemctl start mongodb
```

### Q3: 爬了十几页就 0 条数据

**A:** 大概率被风控了。检查:
1. 是否登录了淘宝 (Cookie 是否有效)
2. 是否启用了 Selenium
3. 看日志里有没有 "疑似被风控" 的提示
4. 加代理、拉长延迟再试

### Q4: 标题里带 `<span class="H">` 这种高亮标签怎么办?

**A:** 已在 `_build_item_from_auction` 里用正则去掉了,如果还有问题,在 `DataCleaningPipeline` 里加清洗逻辑。

### Q5: 怎么爬更多页 (100 页以上)?

**A:** 淘宝搜索页码上限大概是 100 页 (4400 个商品),超过会重复返回最后一页。要更多数据,改用其他维度:
- 不同的关键词
- 不同的排序方式 (综合 / 销量 / 价格 各跑一遍)
- 不同的价格区间筛选 (淘宝搜索支持 `filter` 参数)

### Q6: 我想采集天猫的数据?

**A:** 把 `--keywords` 换一下就行。代码里 `allowed_domains` 已经包含 `tmall.com`, `s.taobao.com` 的搜索结果也包含天猫商品。

---

## 📝 License

仅供学习研究使用,商业用途需自行承担法律责任。
