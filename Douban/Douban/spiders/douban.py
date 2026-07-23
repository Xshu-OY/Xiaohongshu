import scrapy
from Douban.items import DoubanItem
import re


class DoubanSpider(scrapy.Spider):
    name = "douban"
    allowed_domains = ["douban.com"]
    start_urls = ["https://movie.douban.com/top250"]

    def parse(self, response):
        movie_list = response.xpath('//ol[@class="grid_view"]/li')

        for movie in movie_list:
            item = DoubanItem()

            # 提取标题
            title = movie.xpath('.//span[@class="title"][1]/text()').extract_first()
            item['title'] = title.strip() if title else None

            # 提取信息（改进版：更健壮的解析）
            info_text = movie.xpath('.//div[@class="bd"]/p[1]').extract_first()
            if info_text:
                # 提取导演（多种可能的格式）
                director_patterns = [
                    r'导演[：:]\s*([^/主演\n]+?)(?=\s*/|\s+主演:|$|\n)',
                    r'导演[：:]\s*([^\n]+?)(?=\n|$)'
                ]
                director = None
                for pattern in director_patterns:
                    match = re.search(pattern, info_text)
                    if match:
                        director = re.sub(r'\s+', ' ', match.group(1).strip())
                        break
                item['director'] = director

                # 提取主演（多种可能的格式）
                actor_patterns = [
                    r'主演[：:]\s*([^/\n]+?)(?=\s*/|\n|$)',
                    r'主演[：:]\s*([^\n]+?)(?=\n|$)'
                ]
                actor = None
                for pattern in actor_patterns:
                    match = re.search(pattern, info_text)
                    if match:
                        actor = re.sub(r'\s+', ' ', match.group(1).strip())
                        break
                item['actor'] = actor

                # 提取年份、地区、类型
                year_match = re.search(r'(\d{4})', info_text)
                item['year'] = year_match.group(1) if year_match else None

                # 提取地区和类型（处理多种格式）
                region_genre_match = re.search(r'\d{4}\s*/\s*([^<]+?)\s*</p>', info_text)
                if region_genre_match:
                    region_genre = region_genre_match.group(1).strip()
                    parts = [p.strip() for p in region_genre.split('/') if p.strip()]
                    if len(parts) >= 2:
                        item['region'] = parts[-2].strip()
                        item['genre'] = parts[-1].strip()
                    elif len(parts) == 1:
                        item['genre'] = parts[0].strip()

            # 提取评分
            score = movie.xpath('.//span[@class="rating_num"]/text()').extract_first()
            item['score'] = score.strip() if score else None

            # 提取评价人数
            people_num = movie.xpath('.//div[@class="bd"]/div/span[4]/text()').extract_first()

            # 如果方案1失败，尝试方案2：正则匹配
            if not people_num or '人评价' not in people_num:
                star_html = movie.xpath('.//div[@class="star"]').extract_first()
                if star_html:
                    people_num_match = re.search(r'(\d+人评价)', star_html)
                    people_num = people_num_match.group(1) if people_num_match else None

            item['people_num'] = people_num.strip() if people_num else None

            # 提取简介
            preview = movie.xpath('.//p[@class="quote"]/span/text()').extract_first()
            item['preview'] = preview.strip() if preview else None

            yield item

        # 翻页逻辑（确保正确生成下一页URL）
        next_page = response.xpath('//span[@class="next"]/a/@href').extract_first()
        if next_page:
            next_url = response.urljoin(next_page)
            self.logger.info(f"爬取下一页: {next_url}")
            yield scrapy.Request(url=next_url, callback=self.parse)