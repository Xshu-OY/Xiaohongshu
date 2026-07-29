from DrissionPage import ChromiumPage
from datetime import datetime
import json

db = ChromiumPage()

# 使用正确的关键词和URL
url = 'https://www.xiaohongshu.com/explore/69bd654d000000001f007c97?xsec_token=ABv8WihKTeMMm5FeBZTS2-g5j6zGD2njIW2QSUw_QDq1Q=&xsec_source=pc_search&source=web_explore_feed'
db.listen.start('comment/page')
db.get(url)

resp=db.listen.wait(timeout=20)

json_data=resp.response.body

comments_list=json_data['data']['comments']
print(comments_list)

all_comment=[]
for comment in comments_list:
    item=[]
    note_info={}
    note_info['id']=comment['id']
    createtime=comment['create_time']
    note_info['note_id']=comment['note_id']
    note_info['create_time']=str(datetime.fromtimestamp(int(createtime/1000)))
    user_info={}
    user_info['nickname'] = comment['user_info']['nickname']
    user_info['user_id'] = comment['user_info']['user_id']
    user_info['ip_location']=comment['ip_location']
    sub_comment = {}
    sub_comment['sub_comment_cursor']=comment['sub_comment_cursor']
    sub_comment_count=int(comment['sub_comment_count'])
    sub_comment_index=comment['sub_comments']
    item.append(note_info)
    item.append(user_info)
    for i in range(len(sub_comment_index)):
        sub_comment[f'{i}']={
            'ReplyCommentUserNichName':sub_comment_index[i]['user_info']['nickname'],
            'ReplyCommentUserId':sub_comment_index[i]['user_info']['user_id'],
            'ReplyCommentUserLikeCount':sub_comment_index[i]['like_count']
        }
    item.append(sub_comment)
    all_comment.append(item)

# all_comment = []
# for comment in comments_list:
#     note_info = {
#         'id': comment['id'],
#         'note_id': comment['note_id'],
#         'create_time': str(datetime.fromtimestamp(comment['create_time'] // 1000)),
#         'content': comment['content'],           # ← 补上正文
#         'ip_location': comment['ip_location']
#     }
#
#     user_info = {
#         'nickname': comment['user_info']['nickname'],   # ← 修正路径
#         'user_id': comment['user_info']['user_id'],     # ← 修正路径
#         'ip_location': comment['ip_location']
#     }
#
#     sub_comments_data = comment['sub_comments']
#     sub_comment_dict = {
#         'sub_comment_cursor': comment['sub_comment_cursor'],
#         'replies': []
#     }
#     for sub in sub_comments_data:                        # ← 按实际长度遍历
#         sub_comment_dict['replies'].append({
#             'nickname': sub['user_info']['nickname'],
#             'user_id': sub['user_info']['user_id'],
#             'like_count': sub['like_count'],
#             'content': sub['content']
#         })
#
#     all_comment.append({
#         'note_info': note_info,
#         'user_info': user_info,
#         'sub_comments': sub_comment_dict
#     })

with open('xhsDate_Macbook_2.json','w',encoding='utf-8') as f:
        json.dump(all_comment, f, ensure_ascii=False, indent=2)


