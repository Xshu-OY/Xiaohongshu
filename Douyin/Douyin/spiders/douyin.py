from typing import Iterable, Any
import scrapy
from jsonpath import jsonpath
import json
import logging
import time
import random

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class DouyinSpider(scrapy.Spider):
    name = "douyin"
    allowed_domains = ["douyin.com"]
    AWEME_ID = "7665997570811907370"
    PAGE_SIZE = 20  # 每页20条，避免单页请求过大触发风控

    # 新增控制参数
    batch_size = 500  # 每爬取500条休息1分钟
    crawled_count = 0  # 已爬取总数
    batch_rest_time = 60  # 批次休息时间（秒）

    def start_requests(self):
        base_params = {
            # （保留之前的base_params内容）
            "device_platform": "webapp",
            "aid": "6383",
            "channel": "channel_pc_web",
            "aweme_id": self.AWEME_ID,
            # ... 其他固定参数
        }
        yield self._create_comment_request(cursor=0, count=self.PAGE_SIZE, base_params=base_params)

    def _create_comment_request(self, cursor: int, count: int, base_params: dict):
        # （保留之前的_create_comment_request逻辑）
        # 新增：动态延迟（在请求前随机休息0.5-1.5秒，增强随机性）
        time.sleep(random.uniform(0.5, 1.5))

        base_url = "https://www.douyin.com/aweme/v1/web/comment/list/?"
        base_params["cursor"] = str(cursor)
        base_params["count"] = str(count)
        # 注意：a_bogus需要定期更新
        base_params["a_bogus"] = "你的最新a_bogus值"

        url = base_url + "&".join([f"{k}={v}" for k, v in base_params.items()])

        headers = {
            "User-Agent": random.choice([
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 Edg/123.0.0.0",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
            ]),
            "Referer": f"https://www.douyin.com/video/{self.AWEME_ID}",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Cookie": "enter_pc_once=1; UIFID_TEMP=d9c83d80110ac3c8e785b8c343d751a11fe18d1882e6e45bacc56136cf7b8ae9ae656b0eacd93f3fe2ee022cf97d37f7fa8e5df0ed4e6814e2db044fee584a75653b6b1ce039a50b66dfbd4675a43254826c5911f9aed7226c121b398207ece3852c94a3aa1cefd464b7c6f3fb4e594b; s_v_web_id=verify_mmvpgjjx_9xIQI0fm_vmGD_4o2L_8PxI_6jALvfKk3j1q; hevc_supported=true; dy_swidth=1536; dy_sheight=960; passport_csrf_token=959db4e38675bf7ab959a82f64a8a233; passport_csrf_token_default=959db4e38675bf7ab959a82f64a8a233; fpk1=U2FsdGVkX19aLo7jLtNxqq3f/owmZKYy1RYMF7QMSuZh7rfisowKKQu/99ho/N1ZgANA4JW0vE6VzHiok5YBwg==; fpk2=d18e73137d21a5f9c90eef45302b8ff1; is_dash_user=1; UIFID=d9c83d80110ac3c8e785b8c343d751a11fe18d1882e6e45bacc56136cf7b8ae9ae656b0eacd93f3fe2ee022cf97d37f7ad5c5673eba8149070c1097278ca35bb61ac07b6baacad5012823d1c3b77eb900e4626f62ee7369db65fe8aa7cdd2761365603521fba22c1f96ba02c9f6de98946bce1cf4af2bd93bd22ee2196d06b3ba9cd8f15b61dae7b1dcecaa6fbb109a5230b6e9fde84b9b1851c05dbaab6d0847c81cb3b1dbb7841c77ef08ab4305c37c0e210652f10d86e5a9d63565fca28a0; bd_ticket_guard_client_web_domain=2; record_force_login=%7B%22timestamp%22%3A1773818035714%2C%22force_login_video%22%3A2%2C%22force_login_live%22%3A0%2C%22force_login_direct_video%22%3A2%7D; passport_mfa_token=CjcusMJ%2F0YQ91oqrU5XdlpxOnn%2B2J9ZZQDv2AFLm5cl4%2BEQ%2Fot6oPmRM9iChPrUpX74juep8WwcAGkoKPAAAAAAAAAAAAABQMohn%2BLQ%2Fozmb8Wec8dJ8b5NQqYFZls0zC4%2FmCSXGOUG75FqjHV72acsaC9AEUqrumRDEtYwOGPax0WwgAiIBA5UdFmo%3D; d_ticket=c6ee4c951b099ce43829213f937bf2a5606fc; passport_assist_user=CkGq_3Rxy-l6J8icd6uIld3XFATxKvE-CgYUXwRKeJDN-Z_kR0CCS5eGu4Km23RJ-VUlFh2ErsTGQopXJYVPQwB_oBpKCjwAAAAAAAAAAAAAUDKOE3n1s3JrIRn321nTekqutcscP8jPhll8EVjU3sDW7gZcRdlWjR-Th2bO0-8oBggQurWMDhiJr9ZUIAEiAQNEyjjE; n_mh=qQkWlaswlx5THSrIH0eqFK2mbO9sWhbV8KKt1iryWaQ; sid_guard=3ffde91d3e55b112e4c0a05ca9725a39%7C1773818069%7C5183999%7CSun%2C+17-May-2026+07%3A14%3A28+GMT; uid_tt=ba45c2a8f520b2ed3b9cec87e8c17a26; uid_tt_ss=ba45c2a8f520b2ed3b9cec87e8c17a26; sid_tt=3ffde91d3e55b112e4c0a05ca9725a39; sessionid=3ffde91d3e55b112e4c0a05ca9725a39; sessionid_ss=3ffde91d3e55b112e4c0a05ca9725a39; session_tlb_tag=sttt%7C12%7CP_3pHT5VsRLkwKBcqXJaOf________-6sKFPT6x5ZMQ9prD1M_s9ygX9brO1ps0QglA7qyabY5I%3D; is_staff_user=false; sid_ucp_v1=1.0.0-KDRhMTg3YzVkYTViOTVhMDc4NDhlMjI3ODFmMzA0OWM4NjQwNzJkN2EKIQjbhLChls2pBRDVoenNBhjvMSAMMP-E2bQGOAdA9AdIBBoCbGYiIDNmZmRlOTFkM2U1NWIxMTJlNGMwYTA1Y2E5NzI1YTM5; ssid_ucp_v1=1.0.0-KDRhMTg3YzVkYTViOTVhMDc4NDhlMjI3ODFmMzA0OWM4NjQwNzJkN2EKIQjbhLChls2pBRDVoenNBhjvMSAMMP-E2bQGOAdA9AdIBBoCbGYiIDNmZmRlOTFkM2U1NWIxMTJlNGMwYTA1Y2E5NzI1YTM5; _bd_ticket_crypt_cookie=a2cf8ee865510602bc183ca5a0e19032; __security_mc_1_s_sdk_sign_data_key_web_protect=9326df62-4430-ae8e; __security_mc_1_s_sdk_cert_key=b4a754fb-4848-b126; __security_mc_1_s_sdk_crypt_sdk=f4c4f269-48a6-a45c; __security_server_data_status=1; login_time=1773818068648; publish_badge_show_info=%220%2C0%2C0%2C1773818068981%22; SelfTabRedDotControl=%5B%7B%22id%22%3A%227477156602907199515%22%2C%22u%22%3A84%2C%22c%22%3A0%7D%5D; download_guide=%223%2F20260318%2F1%22; strategyABtestKey=%221773883553.291%22; SEARCH_RESULT_LIST_TYPE=%22single%22; csrf_session_id=1743897154d9763eea1cdd01fc2aecca; volume_info=%7B%22isUserMute%22%3Atrue%2C%22isMute%22%3Afalse%2C%22volume%22%3A0.157%7D; ttwid=1%7CsTpFbfcPdnusXgZcEV7THcMwjKS9FL7dZhqOo-99Hgc%7C1773894912%7C0dbe02847cef6c65754858a5ed5274c589547d633fdc5dc907dc6e4a6d82ee94; biz_trace_id=b5e28f8b; odin_tt=c175dbac47584e81b2482b4c79d8a38848ad56af7fe25dd04f2c598f7b80d7a1fb876f7b3597609eb8c4f58d3c310694ea12392b473a2a34ac65b0e31ea9f421; __ac_nonce=069bb87a1005459c46f15; __ac_signature=_02B4Z6wo00f01IK8wKAAAIDDDxR5KHga14yCnMQAAEkZaf; IsDouyinActive=true; home_can_add_dy_2_desktop=%220%22; stream_recommend_feed_params=%22%7B%5C%22cookie_enabled%5C%22%3Atrue%2C%5C%22screen_width%5C%22%3A1536%2C%5C%22screen_height%5C%22%3A960%2C%5C%22browser_online%5C%22%3Atrue%2C%5C%22cpu_core_num%5C%22%3A14%2C%5C%22device_memory%5C%22%3A8%2C%5C%22downlink%5C%22%3A10%2C%5C%22effective_type%5C%22%3A%5C%224g%5C%22%2C%5C%22round_trip_time%5C%22%3A0%7D%22; FOLLOW_LIVE_POINT_INFO=%22MS4wLjABAAAAKD_Uj1gA5CkekKDrN7ZVIu6jfYd0xxLGKDxCcvI5HA5EzVy6vGEexeyh0x6mij2k%2F1773936000000%2F0%2F0%2F1773898235562%22; FOLLOW_NUMBER_YELLOW_POINT_INFO=%22MS4wLjABAAAAKD_Uj1gA5CkekKDrN7ZVIu6jfYd0xxLGKDxCcvI5HA5EzVy6vGEexeyh0x6mij2k%2F1773936000000%2F0%2F0%2F1773898835562%22; bd_ticket_guard_client_data=eyJiZC10aWNrZXQtZ3VhcmQtdmVyc2lvbiI6MiwiYmQtdGlja2V0LWd1YXJkLWl0ZXJhdGlvbi12ZXJzaW9uIjoxLCJiZC10aWNrZXQtZ3VhcmQtcmVlLXB1YmxpYy1rZXkiOiJCRjF4cGNrUDBlOVI4R2o2QWgxOEp5ck9BZzJ2M20xZkR0OEJjWEszN2o5K1F5UmV5bzZTZWo5NE9WVHNDRnlLcUdvcDVKME1QVzA4NFhQdHhHOXI4VlE9IiwiYmQtdGlja2V0LWd1YXJkLXdlYi12ZXJzaW9uIjoyfQ%3D%3D; bd_ticket_guard_client_data_v2=eyJyZWVfcHVibGljX2tleSI6IkJGMXhwY2tQMGU5UjhHajZBaDE4SnlyT0FnMnYzbTFmRHQ4QmNYSzM3ajkrUXlSZXlvNlNlajk0T1ZUc0NGeUtxR29wNUowTVBXMDg0WFB0eEc5cjhWUT0iLCJ0c19zaWduIjoidHMuMi43MWZlMTQ5ZTM3ZjZhZGQ5OTBkZjljYzc4ZjQzMjVkNWU3ZGExMWJjNWIyODk2ZjVjOGYyMzE3OTc5OTI2MWI5YzRmYmU4N2QyMzE5Y2YwNTMxODYyNGNlZGExNDkxMWNhNDA2ZGVkYmViZWRkYjJlMzBmY2U4ZDRmYTAyNTc1ZCIsInJlcV9jb250ZW50Ijoic2VjX3RzIiwicmVxX3NpZ24iOiIxRVFnMVhCeVlSdVF1ZHU3dFJnTEtkTHVQK3RjVTJBUkFnQTllZHBsL3Q0PSIsInNlY190cyI6IiNiUEhBdEFNM3JnRCt0bGVtRWpyTkpGWEJiOHNyTWh4V1RibFIvQ3hZelRwSm1NbEtsWW5OS0FrSHh1cy8ifQ%3D%3D"  # 替换为有效Cookie
        }

        return scrapy.Request(
            url=url,
            headers=headers,
            callback=self.parse,
            meta={"cursor": cursor, "base_params": base_params},
            dont_filter=True
        )

    def parse(self, response):
        try:
            py_data = json.loads(response.text)

            # 检查是否被风控
            if "status_code" in py_data and py_data["status_code"] != 0:
                logging.error(f"风控拦截：{py_data.get('status_msg', '未知错误')}")
                # 风控后强制休息5分钟
                time.sleep(300)
                return

            if "comments" not in py_data or not py_data["comments"]:
                logging.info("没有更多评论数据，爬虫结束")
                return

            # 统计已爬取数量
            current_page_count = len(py_data["comments"])
            self.crawled_count += current_page_count
            logging.info(f"已爬取{self.crawled_count}条评论（本次{current_page_count}条）")

            # 提取评论数据（保留之前的逻辑）
            for comment in py_data["comments"]:
                try:
                    nickname = comment["user"].get("nickname", "未知用户")
                    unique_id = comment["user"].get("unique_id", "")
                    short_id = comment["user"].get("short_id", "未知账号")
                    user_account = unique_id if unique_id else short_id
                    comment_text = comment.get("text", "无内容")

                    # 修复：ip_label可能是字符串或字典，需要判断类型
                    ip_label = comment.get('ip_label', '')
                    if isinstance(ip_label, dict):
                        ip = ip_label.get('ip', '未知IP')
                    else:
                        ip = ip_label if ip_label else '未知IP'

                    yield {
                        "user_name": nickname,
                        "user_account": user_account,
                        "comments_": comment_text,
                        "ip": ip
                    }
                except Exception as e:
                    logging.error(f"解析单条评论失败: {str(e)}")
                    continue

            # 分批休息控制
            if self.crawled_count % self.batch_size == 0:
                logging.info(f"已爬取{self.crawled_count}条，休息{self.batch_rest_time}秒...")
                time.sleep(self.batch_rest_time)

            # 分页逻辑（保留）
            next_cursor = py_data.get("cursor", 0)
            has_more = py_data.get("has_more", False)

            # 爬取到2万条后停止
            if self.crawled_count >= 20000:
                logging.info("已爬取2万条评论，达到目标数量，停止爬虫")
                return

            if has_more and next_cursor > response.meta["cursor"]:
                yield self._create_comment_request(
                    cursor=next_cursor,
                    count=self.PAGE_SIZE,
                    base_params=response.meta["base_params"]
                )
            else:
                logging.info("已获取所有评论，总计：%s条", self.crawled_count)

        except json.JSONDecodeError:
            logging.error("JSON解析失败，响应内容：%s", response.text[:500])
            # 解析失败后休息10秒
            time.sleep(10)
        except Exception as e:
            logging.error(f"解析评论失败：{str(e)}", exc_info=True)
            # 未知错误休息10秒
            time.sleep(10)