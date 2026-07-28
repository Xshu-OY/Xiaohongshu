import asyncio
import json
import re
import requests
import scrapy
from DrissionPage import ChromiumPage
import time
from Xiaohongshu.items import XiaohongshuItem

class XhsSpider(scrapy.Spider):
    name = "xhs"
    allowed_domains = ["xiaohongshu.com"]

    custom_settings = {
        'AUTOTHROTTLE_ENABLED': False,
        'DOWNLOAD_DELAY': 0,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
    }

    def __init__(self, keyword='ThinkPad电脑', max_pages=100, page_size=20, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.keyword = keyword
        self.max_pages = int(max_pages)
        self.page_size = int(page_size)

    def start_requests(self):
        page_num = 1
        has_more = True

        while has_more and page_num <= self.max_pages:
            self.logger.info(f"正在爬取第 {page_num} 页...")

            try:
                items, has_more = self.get_notes_data(page_num, self.page_size)

                for item in items:
                    if item.get('model_type') != 'note':
                        continue
                    note_card = item.get('note_card')
                    if not note_card:
                        continue

                    note_data = self.extract_note_detail(item)
                    xhs_item = XiaohongshuItem()
                    xhs_item.update(note_data)
                    yield xhs_item

                    time.sleep(1)

                page_num += 1
                time.sleep(2)

            except Exception as e:
                self.logger.error(f"第 {page_num} 页爬取失败: {str(e)}")
                has_more = False

    def get_notes_data(self, page_num, page_size):
        db = ChromiumPage()
        url = f'https://www.xiaohongshu.com/search_result_ai?keyword={self.keyword}&source=web_explore_feed&type=51&page={page_num}&size={page_size}'

        db.listen.start('search/notes')
        db.get(url)

        try:
            r = db.listen.wait(timeout=15)
            json_data = r.response.body
            return json_data.get('data', {}).get('items', []), json_data.get('data', {}).get('has_more', False)
        finally:
            db.close()

    def extract_note_detail(self, item):
        data = {}
        note_card = item.get('note_card', {})
        user = note_card.get('user', {})
        interact_info = note_card.get('interact_info', {})

        image_list = note_card.get('image_list', [])
        img_urls = []
        for img_item in image_list:
            info_list = img_item.get('info_list', [])
            for info in info_list:
                if info.get('image_scene') == 'WB_DFT':
                    img_urls.append(info.get('url', ''))
                    break

        data = {
            'id': item.get('id', ''),
            'model_type': item.get('model_type', ''),
            'title': note_card.get('display_title', '未获取到标题'),
            'xsec_token': item.get('xsec_token', ''),
            'type': note_card.get('type', ''),
            'avatar': user.get('avatar', ''),
            'nickname': user.get('nickname') or user.get('nick_name', ''),
            'user_id': user.get('user_id', ''),
            'comment_count': interact_info.get('comment_count', '0'),
            'like_count': interact_info.get('liked_count', '0'),
            'collect_count': interact_info.get('collected_count', '0'),
            'share_count': interact_info.get('shared_count', '0'),
            'publish_time': note_card.get('corner_tag_info', [{}])[0].get('text', ''),
            'img_list': img_urls,
            'cover_url': note_card.get('cover', {}).get('url_default', ''),
        }

        url_note_link = f"https://www.xiaohongshu.com/explore/{data['id']}?xsec_token={data['xsec_token']}&xsec_source=pc_search&source=web_explore_feed"
        data['source_url'] = url_note_link

        headers_ = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://xiaohongshu.com/',
            'Cookie': 'abRequestId=0899170b-36f0-5163-8d1d-6c694de4f876; a1=19d84e2b0caumeqhebpu5hzeap82h0xrt2wpcjdi250000502051; webId=32034a6c7ff17f799731dc31b0aca937; gid=yjfY4dJDd29KyjfY4dJD8JVfS076dAxdDU72E3Jxud0UYU28Jx8CFS88828J82y88WqfYjy2; xsecappid=xhs-pc-web; x-rednote-datactry=CN; x-rednote-holderctry=CN; ets=1784468314478; web_session=040069b28ce9056f70da622e5d384bd3ef1db9; id_token=VjEAAFQ6ywibh5zLhxoCrJNKXBRRttZZo9One3zlJy/S5OBw+n1OejWwe35Sr+4WInZNktTsidIvkmk6LDKg/kPK3l9Bg+uAsfPW4mzlqRe7fPnr6uZ+E3HVFwYZzHHApZW2fwRf; websectiga=cf46039d1971c7b9a650d87269f31ac8fe3bf71d61ebf9d9a0a87efb414b816c; acw_tc=0a00d62f17852334175952357e4ed8de47277f3e8809cd3147434ea0a3c971; webBuild=6.36.1; loadts=1785233670077; unread={%22ub%22:%226a6485860000000001032255%22%2C%22ue%22:%226a60abba00000000110043ca%22%2C%22uc%22:29}',
        }

        try:
            resp = requests.get(url_note_link, headers=headers_, timeout=10)
            resp.encoding = 'utf-8'
            html_text = resp.text
            match = re.search(r'<meta property="og:description" content="([^"]*)"', html_text)
            data['content'] = match.group(1).strip() if match else '未获取到内容'
        except Exception as e:
            data['content'] = f'请求失败: {str(e)}'

        return data