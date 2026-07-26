import json
import requests
import re
from DrissionPage import ChromiumPage

db = ChromiumPage()

db.listen.start('search/notes')
db.get(
    'https://www.xiaohongshu.com/search_result_ai?keyword=%25E7%2594%25B5%25E8%2584%2591&source=web_explore_feed&type=51')

r = db.listen.wait()
json_data = r.response.body

print(json_data)

items = json_data['data']['items']

num1 = 0
total_list = {}
for item in items:
    # 跳过非 note 类型的 item（如 hot_query）
    if item.get('model_type') != 'note':
        continue

    note_card = item.get('note_card')
    if not note_card:
        continue

    user = note_card.get('user', {})
    interact_info = note_card.get('interact_info', {})

    data = {
        'id': item.get('id'),
        'avatar': user.get('avatar'),
        'nickname': user.get('nickname') or user.get('nick_name'),
        'model_type': item.get('model_type'),
        'xsec_token': item.get('xsec_token'),
        'comment_count': interact_info.get('comment_count'),
        'like_count': interact_info.get('liked_count'),
        'user_id': user.get('user_id'),
        'collect_count': interact_info.get('collected_count')
    }

    total_list[num1] = data

    headers_ = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36',
        'Referer': 'https://xiaohongshu.com/',
        'Cookie': 'abRequestId=ab511838-4589-5562-b15c-2e6124b07b77; ets=1785048967554; xsecappid=xhs-pc-web; a1=19f9d35a9e3344lflh9cxfn043am7wmb2a697xv3n50000313004; webId=e7553d66cc09417e58e8a25c5acdef33; gid=yjijfq2Df0J8yjijfq20j0Chdqq441i1xjSCKqIiI84q0j286WE6DW888qyq8848iYdDSfqy; web_session=040069b28ce9056f70dad7e750384ba34486c3; id_token=VjEAAMZiYTJOJy2kID/DQroEnfaJLa50CFQDaAd3sCaZ0/XEnmeU6VPMCsneRCV+3wdtnfQTd6qbAw1TS91xc9xENeA6ufI5wMVpdzPY29xHrRCuTcsOpR3Fdoz5pX9Uwa9JGCon; x-rednote-datactry=CN; x-rednote-holderctry=CN; webBuild=6.34.5; loadts=1785050495834; websectiga=6169c1e84f393779a5f7de7303038f3b47a78e47be716e7bec57ccce17d45f99; sec_poison_id=4ed639b9-821b-48c8-b671-5ac7de169705; unread={%22ub%22:%226a603de40000000011019be5%22%2C%22ue%22:%226a61c6d8000000000401f863%22%2C%22uc%22:27}',
    }

    url = f'https://www.xiaohongshu.com/explore/{data['id']}?xsec_token={data["xsec_token"]}&xsec_source=pc_search&source=web_explore_feed'

    try:
        response = requests.get(url, headers=headers_).text

        # 使用更健壮的方式提取数据，避免索引错误
        title_match = re.findall('<meta property="og:title" content="(.*?)"/>', response)
        content_match = re.findall('<meta property="og:description" content="(.*?)"/>', response)
        noteurlLink_match = re.findall('<meta property="og:url" content="(.*?)"/>', response)
        img_list = re.findall('<meta property="og:image" content="(.*?)"/>', response)

        # 只有当所有必要数据都获取到才保存
        if title_match and content_match and noteurlLink_match:
            data['title'] = title_match[0]
            data['content'] = content_match[0]
            data['noteUrlLink'] = noteurlLink_match[0]
            data['img_list'] = img_list
        else:
            # 如果页面没有预期数据，使用note_card中的display_title作为备选
            data['title'] = note_card.get('display_title', '未获取到标题')
            data['content'] = '未获取到内容'
            data['noteUrlLink'] = url
            data['img_list'] = img_list

            print(f"警告：ID {data['id']} 的详情页数据不完整，使用备选数据")

    except Exception as e:
        # 请求失败时使用备选数据
        data['title'] = note_card.get('display_title', '未获取到标题')
        data['content'] = f'请求失败: {str(e)}'
        data['noteUrlLink'] = url
        data['img_list'] = []

        print(f"错误：ID {data['id']} 请求失败 - {str(e)}")

    num1 += 1

with open('xhsData.json', 'w', encoding='utf-8') as f:
    json.dump(total_list, f, ensure_ascii=False, indent=2)

print(f"数据保存完成，共保存 {num1} 条记录")