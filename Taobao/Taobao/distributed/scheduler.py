# 创建分布式调度器模块
# D:\python_files\pythonProject\Taobao / Taobao / distributed / scheduler.py
"""分布式调度器"""

import redis
import json
import time
import random
from datetime import datetime


class DistributedScheduler:
    """分布式任务调度器"""

    def __init__(self, redis_host='localhost', redis_port=6379, redis_db=0):
        self.redis_client = redis.Redis(host=redis_host, port=redis_port, db=redis_db)
        self.task_queue_key = 'taobao:crawler:task_queue'
        self.processed_key = 'taobao:crawler:processed'
        self.stats_key = 'taobao:crawler:stats'

    def add_task(self, url, keyword, priority=1):
        """添加爬取任务"""
        task = {
            'url': url,
            'keyword': keyword,
            'priority': priority,
            'timestamp': datetime.now().isoformat(),
            'status': 'pending'
        }
        # 使用优先级队列（简单实现）
        self.redis_client.zadd(self.task_queue_key, {json.dumps(task): priority})

    def get_task(self):
        """获取一个待处理任务"""
        # 获取最高优先级任务
        tasks = self.redis_client.zrange(self.task_queue_key, 0, 0, desc=True, withscores=True)
        if tasks:
            task_json, _ = tasks[0]
            task = json.loads(task_json)
            # 从队列中移除
            self.redis_client.zrem(self.task_queue_key, task_json)
            return task
        return None

    def mark_processed(self, url):
        """标记URL已处理"""
        self.redis_client.sadd(self.processed_key, url)

    def is_processed(self, url):
        """检查URL是否已处理"""
        return self.redis_client.sismember(self.processed_key, url)

    def get_stats(self):
        """获取爬虫统计信息"""
        stats = {
            'pending_tasks': self.redis_client.zcard(self.task_queue_key),
            'processed_count': self.redis_client.scard(self.processed_key),
            'last_update': datetime.now().isoformat()
        }
        return stats

    def clear_tasks(self):
        """清空所有任务"""
        self.redis_client.delete(self.task_queue_key)

    def distribute_keywords(self, keywords, num_workers=4):
        """
        分布式关键词分配
        将关键词均匀分配给各个worker
        """
        worker_tasks = {}
        for i, keyword in enumerate(keywords):
            worker_id = i % num_workers
            if worker_id not in worker_tasks:
                worker_tasks[worker_id] = []
            worker_tasks[worker_id].append(keyword)
        return worker_tasks


class TaskManager:
    """任务管理器"""

    def __init__(self, scheduler):
        self.scheduler = scheduler
        self.base_url = "https://s.taobao.com/search"

    def generate_tasks_for_keyword(self, keyword, max_pages=100):
        """为关键词生成所有页面任务"""
        for page in range(1, max_pages + 1):
            url = f"{self.base_url}?q={keyword}&imgfile=&commend=all&ssid=s5-e&search_type=item&sourceId=tb.index&bcoffset=4&p4ppushleft=1,48&page={page}"
            if not self.scheduler.is_processed(url):
                self.scheduler.add_task(url, keyword, priority=max_pages - page)

    def generate_all_tasks(self, keywords):
        """为所有关键词生成任务"""
        for keyword in keywords:
            self.generate_tasks_for_keyword(keyword)
            # 随机延迟避免被限流
            time.sleep(random.randint(1, 3))


# 示例使用
if __name__ == '__main__':
    scheduler = DistributedScheduler()
    task_manager = TaskManager(scheduler)

    keywords = ["电脑", "手机", "衣服", "鞋子", "化妆品"]
    task_manager.generate_all_tasks(keywords)

    stats = scheduler.get_stats()
    print(f"任务统计: {stats}")