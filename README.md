在xhs_2文件的基础上，二外实现爬取每个文案下的评论数据，包括id,note_id,create_time,content,ip_location,nickname,user_id,ip_location,sub_comment_cursor,replies
```python
all_comment = []
for comment in comments_list:
    note_info = {
        'id': comment['id'],
        'note_id': comment['note_id'],
        'create_time': str(datetime.fromtimestamp(comment['create_time'] // 1000)),
        'content': comment['content'],           # ← 补上正文
        'ip_location': comment['ip_location']
    }

    user_info = {
        'nickname': comment['user_info']['nickname'],   # ← 修正路径
        'user_id': comment['user_info']['user_id'],     # ← 修正路径
        'ip_location': comment['ip_location']
    }

    sub_comments_data = comment['sub_comments']
    sub_comment_dict = {
        'sub_comment_cursor': comment['sub_comment_cursor'],
        'replies': []
    }
    for sub in sub_comments_data:                        # ← 按实际长度遍历
        sub_comment_dict['replies'].append({
            'nickname': sub['user_info']['nickname'],
            'user_id': sub['user_info']['user_id'],
            'like_count': sub['like_count'],
            'content': sub['content']
        })

    all_comment.append({
        'note_info': note_info,
        'user_info': user_info,
        'sub_comments': sub_comment_dict
    })
```
