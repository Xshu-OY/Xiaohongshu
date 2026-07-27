小红书数据爬虫代码详解文档
1. 代码概述
本代码是一个小红书（Xiaohongshu）搜索结果数据爬虫，通过模拟浏览器行为抓取指定关键词（如"ThinkPad电脑"）的笔记内容。代码主要用于数据采集场景，可获取笔记的标题、作者信息、图片、互动数据（点赞、评论、收藏等）以及正文内容。 该项目属于Web数据采集脚本，适用于市场调研、竞品分析、内容聚合等应用场景。

2. 代码结构总览
---
xiaohongshu.py
│
├── get_notes_data(page_num, page_size)
│   ├── ChromiumPage 初始化
│   ├── 构造搜索URL
│   ├── 监听API响应
│   └── 返回笔记列表和has_more标志
│
├── extract_note_detail(item)
│   ├── 提取基本信息（id、title、user等）
│   ├── 提取图片列表
│   ├── 构造详情页URL
│   ├── 发送HTTP请求获取正文
│   └── 使用正则提取og:description
│
└── main()
    ├── 初始化数据容器
    ├── 循环分页爬取
    │   ├── 调用get_notes_data()
    │   ├── 遍历items调用extract_note_detail()
    │   └── 控制请求间隔（sleep 2秒）
    └── 保存JSON文件
---
主流程：启动 → 分页请求搜索结果 → 遍历每条笔记 → 提取详情 → 存储JSON → 结束

3. 各模块/函数/类详解
3.1 get_notes_data 函数
|--|--|--|--|
|模块名称|功能描述|关键逻辑说明|依赖关系|
|get_notes_data|获取小红书搜索结果分页数据|通过DrissionPage监听API响应，捕获JSON格式的搜索结果|	依赖ChromiumPage、xhs_1模块 |

关键逻辑逐行解读：
```python
from DrissionPage import ChromiumPage
def get_notes_data(page_num=1, page_size=20):
    """获取搜索结果数据，支持分页"""
    db = ChromiumPage()  # 创建无头浏览器实例
    
    # 构造搜索URL，关键词为URL编码的"ThinkPad电脑"
    url = f'https://www.xiaohongshu.com/search_result_ai?keyword=ThinkPad%25E7%2594%25B5%25E8%2584%2591&source=web_explore_feed&type=51&page={page_num}&size={page_size}'
    
    db.listen.start('search/notes')  # 开始监听search/notes接口
    db.get(url)  # 访问搜索页面
    
    try:
        r = db.listen.wait(timeout=15)  # 等待响应，最长15秒
        json_data = r.response.body  # 获取响应体（JSON格式）
        # 返回笔记列表和是否还有更多数据
        return json_data.get('data', {}).get('items', []), json_data.get('data', {}).get('has_more', False)
    finally:
        db.close()  # 确保浏览器实例被关闭
```
设计技巧：
- 使用上下文管理器模式（try-finally）确保资源释放
- 通过DrissionPage监听API响应，捕获JSON格式的搜索结果
- 采用API监听方式而非直接requests，提高成功率
- 默认分页参数page_size=20，符合平台常规设置

3.2 extract_note_detail 函数
|--|--|--|--|
|模块名称|功能描述|关键逻辑说明|依赖关系|
|extract_note_detail|从单条笔记item中提取完整信息|先从item提取基础数据，再请求详情页提取正文内容|	依赖requests、re正则模块

核心算法 - 图片URL提取：
```python
# 提取图片列表
image_list = note_card.get('image_list', [])
img_urls = []
for img_item in image_list:
    info_list = img_item.get('info_list', [])
    for info in info_list:
        if info.get('image_scene') == 'WB_DFT':  # 取默认大图
            img_urls.append(info.get('url', ''))
            break

```
关键逻辑逐行解读：

```python
import requests
def extract_note_detail(item):
    """直接从item提取数据，避免请求详情页"""
    data = {}
    note_card = item.get('note_card', {})  # 笔记卡片数据
    user = note_card.get('user', {})  # 用户信息
    interact_info = note_card.get('interact_info', {})  # 互动数据
    
    # 图片提取逻辑（见上方代码块）
    
    # 构造基础数据字典
    data = {
        'id': item.get('id', ''),  # id在item级别，不在note_card中
        'model_type': item.get('model_type', ''),
        'title': note_card.get('display_title', '未获取到标题'),
        'xsec_token': item.get('xsec_token', ''),  # 安全token，用于构造详情页URL
        'type': note_card.get('type', ''),
        'avatar': user.get('avatar', ''),
        'nickname': user.get('nickname') or user.get('nick_name', ''),  # 兼容两种字段名
        'user_id': user.get('user_id', ''),
        'comment_count': interact_info.get('comment_count', '0'),
        'like_count': interact_info.get('liked_count', '0'),
        'collect_count': interact_info.get('collected_count', '0'),
        'share_count': interact_info.get('shared_count', '0'),
        'publish_time': note_card.get('corner_tag_info', [{}])[0].get('text', ''),
        'img_list': img_urls,
        'cover_url': note_card.get('cover', {}).get('url_default', '')
    }
    
    # 构造详情页URL（用于获取正文内容）
    urlNoteLink = f"https://www.xiaohongshu.com/explore/{data['id']}?xsec_token={data['xsec_token']}&xsec_source=pc_search&source=web_explore_feed"
    
    # 构造请求头（包含Cookie、User-Agent等）
    headers_ = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...',
        'Referer': 'https://xiaohongshu.com/',
        'Cookie': 'abRequestId=...; xsecappid=xhs-pc-web; ...'
    }
    
    # 发送请求提取正文（og:description）
    try:
        resp = requests.get(urlNoteLink, headers=headers_, timeout=10)
        resp.encoding = 'utf-8'
        html_text = resp.text
        
        # 正则提取<meta property="og:description" content="...">中的内容
        match = re.search(r'<meta property="og:description" content="([^"]*)"', html_text)
        if match:
            data['content'] = match.group(1).strip()
        else:
            data['content'] = '未获取到内容'
    except Exception as e:
        data['content'] = f'请求失败: {str(e)}'
    
    return data
```

编程技巧：

- 多级字典安全访问：使用.get()方法配合默认值，避免KeyError
- 字段名兼容：user.get('nickname') or user.get('nick_name', '')兼容不同版本API
- 正则表达式提值：使用([^"]*)捕获引号内内容，精准提取og:description
- 异常容错处理：请求失败时不中断程序，使用占位信息记录错误

3.3 main 函数
```python
import time
import json
import requests

def main():
    all_notes = []
    page_num = 1
    page_size = 20
    has_more = True
    max_pages = 5  # 最多爬取5页，可调整
    
    print("开始爬取小红书数据...")
    
    # 分页循环爬取
    while has_more and page_num <= max_pages:
        print(f"正在爬取第 {page_num} 页...")
        
        try:
            items, has_more = get_notes_data(page_num, page_size)
            
            # 遍历每条笔记
            for item in items:
                if item.get('model_type') != 'note':  # 只处理note类型
                    continue
                
                note_card = item.get('note_card')
                if not note_card:
                    continue
                
                note_data = extract_note_detail(item)
                all_notes.append(note_data)
            
            page_num += 1
            time.sleep(2)  # 防止请求过快被封
            
        except Exception as e:
            print(f"第 {page_num} 页爬取失败: {str(e)}")
            break
    
    # 保存数据到JSON文件
    with open('xhsData_ThinkPad电脑_1.json', 'w', encoding='utf-8') as f:
        json.dump(all_notes, f, ensure_ascii=False, indent=2)
    
    print(f"爬取完成！共获取 {len(all_notes)} 条笔记数据")
```

主流程控制：
- 使用while has_more and page_num <= max_pages双重退出条件
- 异常捕获确保单页失败不影响整体流程
- time.sleep(2)实现请求限速，避免被平台封禁

4. 参数配置说明
4.1 函数参数

|参数名称|类型|默认值|取值范围|必填|说明|
|--|--|--|--|--|--|
|page_num|int|1|≥1|否|页码，从1开始|
|page_size|int|20|1-50|否|每页笔记数量|

4.2 全局配置参数
|参数名称|类型|默认值|说明|
|--|--|--|--|
|max_pages|int|5|5|最大爬取页数限制|
|爬取间隔|int|2|2秒|页面间休眠时间|


4.3 搜索配置
|配置项|值|说明|
|--|--|--|
|关键词|ThinkPad%25E7%2594%25B5%25E8%2584%2591|URL编码的"ThinkPad电脑"|
|搜索类型|type=51|小红书AI搜索类型标识|
|来源|source=web_explore_feed|Web端探索信息流|


4.4 环境依赖
|依赖库|版本要求|用途|
|--|--|--|--|
|DrissionPage|最新版|浏览器自动化（ ChromiumPage）|
|requests|最新版|HTTP请求|
|json|内置|JSON数据处理|
|re|内置|正则表达式|
|time|内置|时间控制|


5. 输出结果说明
5.1 输出内容
程序生成JSON文件 xhsData_ThinkPad电脑_1.json，包含以下字段：

|字段名|类型|说明|
|--|--|--|
|id|string|笔记唯一标识|
|model_type|string|数据模型类型|
|title|string|笔记标题|
|xsec_token|string|安全令牌|
|type|string|笔记类型|
|avatar|string|作者头像URL|
|nickname|string|作者昵称|
|user_id|string|作者ID|
|comment_count|string|评论数|
|like_count|string|点赞数|
|collect_count|string|收藏数|
|share_count|string|分享数|
|publish_time	string	发布时间|
|img_list	array	图片URL列表|
|cover_url|string|封面图URL|
|content|string|正文内容（从og:description提取）|

5.2 示例输出

```json
[
  {
    "id": "65f8a1b2000000001e03d29f",
    "model_type": "note",
    "title": "ThinkPad X1 Carbon 2024款测评",
    "nickname": "科技小达人",
    "like_count": "2847",
    "comment_count": "156",
    "collect_count": "892",
    "img_list": [
      "https://sns-img.xhscdn.com/xxx1",
      "https://sns-img.xhscdn.com/xxx2"
    ],
    "content": "这款笔记本真的太好用了，性能强劲，续航持久..."
  }
]

```

5.3 输出格式
- 文件格式：JSON（UTF-8编码）
- 缩进：2个空格
- 中文处理：ensure_ascii=False 保证中文正常显示



6. 运行方法
6.1 环境准备
Python版本：Python 3.8+

安装依赖：
Bash
pip install DrissionPage requests

额外要求：
- Chrome/Chromium浏览器（DrissionPage依赖）
- 网络连接（访问小红书服务器）

6.2 执行步骤
方法一：直接运行
Bash
cd D:\python_files\pythonProject\xhs_1
python xiaohongshu.py

方法二：修改参数后运行
在main()函数中调整：

```python
max_pages = 10  # 增加爬取页数
page_size = 30   # 增加每页数量
```

6.3 运行验证
成功运行后显示：
Plain Text
开始爬取小红书数据...
正在爬取第 1 页...
正在爬取第 2 页...
...
爬取完成！共获取 95 条笔记数据

生成文件 xhsData_ThinkPad电脑_1.json

7. 注意事项
⚠️ 性能与效率
|注意点|说明|
|--|--|
|请求频率|每页间隔2秒，5页约需10-15秒（含网络延迟）|
|内存占用|大量数据时注意内存，避免一次性加载过多|
|网络超时	设置timeout=10防止请求卡死


⚠️ 线程安全与并发
- 单线程设计：本代码为顺序执行，无并发问题
- 浏览器实例：每次调用get_notes_data都会创建和关闭浏览器，需注意资源初始化开销


⚠️ 平台兼容性
|平台|兼容性|
|--|--|
|Windows|	✅ 完全支持|
|Linux	|✅ 支持（需安装Chrome）|
|macOS	|⚠️ 可能存在Chrome路径问题|


⚠️ 数据安全与隐私
- Cookie有效期：代码中的Cookie为硬编码，有效期有限，长期使用需更新
- 敏感信息：请勿将Cookie等敏感信息提交到公开仓库
- robots.txt：请尊重小红书的robots.txt规则

⚠️ 资源管理
- ✅ db.close()在finally块中确保执行
- ✅ HTTP请求使用try-except捕获异常
- ⚠️ 长时间运行时注意Chrome进程残留

8.常见问题及解决方法（FAQ）
|问题现象|根本原因|解决方法|
|--|--|--|
|页面爬取失败，显示空白列表	|Cookie过期或网络请求失败	|更新headers中的Cookie值|
|正则匹配不到content内容	|页面结构变化或og:description不存在	|检查HTML源码，更新正则表达式|
|监听超时（timeout）	|页面加载慢或反爬机制触发	|增加timeout值，或减少并发请求|
|数据缺失（无title/content）	|API返回数据为空或字段名变更	|添加调试日志，检查API响应结构|
|被平台封禁（403/418）	|请求频率过高或IP被标记	|增加sleep时间，使用代理IP|
|浏览器启动失败	|DrissionPage配置问题或Chrome未安装	|检查Chrome安装，或设置chromium_path|


8.1 高级故障排查
问题：长时间运行后数据质量下降
排查步骤：
- 检查Cookie是否过期 → 更新Cookie
- 检查IP是否被限流 → 使用代理池
- 检查平台反爬策略是否更新 → 调整请求头


9. 改进建议
9.1 代码优化
|优化点|当前实现|改进建议|
|--|--|--|
|异常处理	|基础try-except	|细分异常类型，添加重试机制|
|配置管理	|硬编码参数	|迁移到config.json或环境变量|
|Cookie管理	|静态Cookie	|定期自动刷新Cookie|
|并发优化	|单线程顺序执行	|考虑asyncio异步并发（需注意反爬）|

9.2 功能扩展
|扩展方向|实现思路|
|--|--|
|代理池支持	|添加proxy参数，支持IP轮换|
|增量爬取	|对比历史数据，只爬取新增内容|
|数据去重	|基于id字段去重，避免重复采集|
|更丰富字段	|提取评论详情、话题标签等|
|GUI界面	|使用tkinter添加简单的配置界面|

9.3 重构建议
```python
# 当前：面向过程结构
# 推荐：面向对象封装
import requests
class XiaohongshuCrawler:
    def __init__(self, keyword, config):
        self.keyword = keyword
        self.config = config
        self.session = requests.Session()
    
    def fetch_notes(self, page):
        # ...
    
    def extract_detail(self, note_id):
        # ...
    
    def save_to_file(self, filename):
        # ...
```

附录：关键正则表达式

```python

# 提取og:description
r'<meta property="og:description" content="([^"]*)"'

# 匹配解释
# [^"]*  匹配除双引号外的任意字符（捕获正文内容）
```
文档生成时间：2026-07-27
适用代码版本：xiaohongshu.py（当前版本）

