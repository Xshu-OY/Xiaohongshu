import json
import requests
import re
from DrissionPage import ChromiumPage
import time

def get_notes_data(page_num=1, page_size=20):
    """获取搜索结果数据，支持分页"""
    db = ChromiumPage()

    # 使用正确的关键词和URL
    url = f'https://www.xiaohongshu.com/search_result_ai?keyword=手机&source=web_explore_feed&type=51&page={page_num}&size={page_size}'

    db.listen.start('search/notes')
    db.get(url)

    try:
        # r = db.listen.wait(timeout=15)
        # json_data = r.response.body
        r = db.listen.wait(timeout=15)
        if not r:
            print(f"第 {page_num} 页监听超时")
            return [], False
        json_data = r.response.body
        return json_data.get('data', {}).get('items', []), json_data.get('data', {}).get('has_more', False)
    finally:
        db.close()

def extract_note_detail(item):
    """直接从item提取数据，避免请求详情页"""
    data={}
    note_card = item.get('note_card', {})
    user = note_card.get('user', {})
    interact_info = note_card.get('interact_info', {})

    # 提取图片列表
    # image_list = note_card.get('image_list', [])
    # img_urls = []
    # for img_item in image_list:
    #     info_list = img_item.get('info_list', [])
    #     for info in info_list:
    #         if info.get('image_scene') == 'WB_DFT':  # 取默认大图
    #             img_urls.append(info.get('url', ''))
    #             break

    data={
        'id': item.get('id', ''),  # id字段在item级别，不在note_card中
        'model_type': item.get('model_type', ''),
        'title': note_card.get('display_title', '未获取到标题'),
        'xsec_token': item.get('xsec_token', ''),
        # 'type':note_card.get('type',''),
        # 'avatar': user.get('avatar', ''),
        'nickname': user.get('nickname') or user.get('nick_name', ''),
        'user_id': user.get('user_id', ''),
        'comment_count': interact_info.get('comment_count', '0'),
        # 'like_count': interact_info.get('liked_count', '0'),
        # 'collect_count': interact_info.get('collected_count', '0'),
        # 'share_count': interact_info.get('shared_count', '0'),
        # 'publish_time': note_card.get('corner_tag_info', [{}])[0].get('text', ''),
        # 'img_list': img_urls,
        # 'cover_url': note_card.get('cover', {}).get('url_default', '')
    }

    urlNoteLink = f"https://www.xiaohongshu.com/explore/{data['id']}?xsec_token={data['xsec_token']}&xsec_source=pc_search&source=web_explore_feed"

    urlCommentLink=f'https://edith.xiaohongshu.com/api/sns/web/v2/comment/page?note_id={data["id"]}&cursor=&top_comment_id=&image_formats=jpg,webp,avif&xsec_token={data["xsec_token"]}'

    headers_ = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
        'Referer': 'https://xiaohongshu.com/',
        'Cookie': 'abRequestId=ab511838-4589-5562-b15c-2e6124b07b77; xsecappid=xhs-pc-web; a1=19f9d35a9e3344lflh9cxfn043am7wmb2a697xv3n50000313004; webId=e7553d66cc09417e58e8a25c5acdef33; gid=yjijfq2Df0J8yjijfq20j0Chdqq441i1xjSCKqIiI84q0j286WE6DW888qyq8848iYdDSfqy; acw_tc=0a00d58e17851502338816061e1a7d7ab00466a29c2bf7e4b6cc14541041ef; ets=1785150235017; webBuild=6.34.5; loadts=1785150235062; websectiga=634d3ad75ffb42a2ade2c5e1705a73c845837578aeb31ba0e442d75c648da36a; sec_poison_id=36899fe0-2559-4492-8595-de203e24328b; unread={%22ub%22:%226a472a3e00000000070132a3%22%2C%22ue%22:%226a3da29d0000000008032b18%22%2C%22uc%22:24}; web_session=040069b28ce9056f70da507352384b15d0688c; id_token=VjEAAPng2P4eD91i5ZFyEhr48P0Dj/BzyzNKR5qIS5oqJDJIoroctC6nNm4XXl/E9Lrb2ATvjY6ueOLptCut33k2Y9D8sruYC+orkIsoRgKnnbCOl/4QhVqBKy/8hXaQ+ooYgZGe; x-rednote-datactry=CN; x-rednote-holderctry=CN',
    }

    try:
        resp1 = requests.get(urlNoteLink, headers=headers_, timeout=10)
        resp1.encoding = 'utf-8'
        html_text = resp1.text

        resp2 = requests.get(urlCommentLink, headers=headers_, timeout=10)
        resp2.encoding = 'utf-8'
        comment_text = resp2.text
        comment_data = json.loads(comment_text)
        print(type(comment_data),comment_data)

        match = re.search(r'<meta property="og:description" content="([^"]*)"', html_text)
        if match:
            data['content'] = match.group(1).strip()
        else:
            data['content'] = '未获取到内容'
            # print(f"警告：content {data['content']} 的详情页数据不完整，使用备选数据")


        # 提取评论数据


    except Exception as e:
        # 请求失败时使用备选数据
        data['content'] = f'请求失败: {str(e)}'

    return data


def main():
    all_notes = []
    page_num = 1
    page_size = 20
    has_more = True
    max_pages = 5  # 最多爬取5页，可调整

    print("开始爬取小红书数据...")

    while has_more and page_num <= max_pages:
        print(f"正在爬取第 {page_num} 页...")

        try:
            items, has_more = get_notes_data(page_num, page_size)

            for item in items:
                # 只处理note类型
                if item.get('model_type') != 'note':
                    continue

                note_card = item.get('note_card')
                if not note_card:
                    continue

                # 修复：传入item而不是note_card
                note_data = extract_note_detail(item)
                all_notes.append(note_data)

            page_num += 1
            time.sleep(2)  # 防止请求过快被封

        except Exception as e:
            print(f"第 {page_num} 页爬取失败: {str(e)}")
            break

    # 保存数据
    with open('xhsData_手机_1.json', 'w', encoding='utf-8') as f:
        json.dump(all_notes, f, ensure_ascii=False, indent=2)

    print(f"爬取完成！共获取 {len(all_notes)} 条笔记数据")

if __name__ == '__main__':
    main()