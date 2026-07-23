# import pymongo
#
# try:
#     # 连接到本地 MongoDB
#     client = pymongo.MongoClient("mongodb://localhost:27017/")
#
#     # 测试连接
#     client.admin.command('ping')
#     print("MongoDB 连接成功！")
#
#     # 列出所有数据库
#     dbs = client.list_database_names()
#     print("可用数据库:", dbs)
#
#     client.close()
# except Exception as e:
#     print(f"MongoDB 连接失败: {e}")

import pymongo
client = pymongo.MongoClient("mongodb://localhost:27017/")
client["Douban"]["movies"].delete_many({})
client.close()

