import scrapy
from blog.items import BlogItem
import re
import json
from scrapy.exceptions import DropItem

class KaifuSpider(scrapy.Spider):
    name = "kaifu"
    allowed_domains = ["blog.sina.com.cn", "comet.blog.sina.com.cn"]
    start_urls = ["https://blog.sina.com.cn/s/articlelist_1197161814_0_1.html"]

    def __init__(self, *args, **kwargs):
        super(KaifuSpider, self).__init__(*args, **kwargs)
        # 初始化一个空的“记忆账本”，用于记录所有不重复的标题与URL
        self.seen_titles = set()
        self.seen_urls = set()

    def parse(self, response):
        # 解析列表页：文章链接
        article_links = response.xpath('//div[@class="articleCell SG_j_linedot1"]/p[1]/span[2]/a/@href').getall()
        for link in article_links:
            if link in self.seen_urls:
                continue
            self.seen_urls.add(link)
            yield response.follow(link, callback=self.parse_detail)

        # 翻页逻辑
        next_page = response.xpath('//li[@class="SG_pgnext"]/a/@href').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_detail(self, response):
        item = BlogItem()
        item['url'] = response.url

        title = response.xpath('//div[@class="articalTitle"]/h2/text()').get()
        publish_time = response.xpath('//span[contains(@class, "time")]/text()').get()
        content_p = response.xpath('//div[contains(@id, "sina_keyword_ad_area2")]//text()').getall()
        tags = response.xpath('//td[@class="blog_tag"]/h3/text()').getall()
        classification = response.xpath('//td[@class="blog_class"]/a/text()').get()

        # 标题清洗
        if title:
            title = title.strip().replace('\xa0', ' ').replace('\u200b', '')
            item['title'] = title
        else:
            item['title'] = '无标题'

        # 标题唯一性检查
        if item['title'] in self.seen_titles and item['title'] != '无标题':
            raise DropItem(f"发现重复的标题，予以丢弃: {item['title']}")
        if item['title'] != '无标题':
            self.seen_titles.add(item['title'])

        # 发布时间
        item['publish_time'] = publish_time.strip('()') if publish_time else '文章创建时间不可见'

        # 正文处理
        if content_p:
            content_full = "".join(content_p)
            content_no_nbsp = content_full.replace('\xa0', ' ')
            content_no_zwsp = content_no_nbsp.replace('\u200b', '')
            # 合并多余空白
            item['content'] = re.sub(r'\s{2,}', '\n', content_no_zwsp).strip()
        else:
            item['content'] = '正文内容不可见'

        # 标签
        item['tag'] = ','.join([t.strip() for t in tags if t.strip()]) if tags else '无标签'

        # 分类
        item['classification'] = classification.strip() if classification else '无分类'

        # 解析动态数据所需 ID
        article_id_match = re.search(r'blog_([a-zA-Z0-9_]+)\.html', response.url)
        if article_id_match:
            article_id = article_id_match.group(1)
            article_uid = article_id[:8]
            article_aid = article_id[-6:]

            ajax_url = f"https://comet.blog.sina.com.cn/api?maintype=num&uid={article_uid}&aids={article_aid}"
            yield scrapy.Request(
                url=ajax_url,
                callback=self.parse_ajax,
                meta={'item': item, 'article_aid': article_aid},
                headers={'Referer': response.url,
                         'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
            )
        else:
            # 若未匹配到动态数据ID，仍然产出静态数据
            item['read_count'] = 0
            item['comment_count'] = 0
            item['like_count'] = 0
            item['favorite_count'] = 0
            yield item

    def parse_ajax(self, response):
        item = response.meta['item']
        aid = response.meta['article_aid']

        # comet接口返回前后会包裹无关字符，需截取JSON主体
        start_index = response.text.find('{')
        end_index = response.text.rfind('}')
        json_string = response.text[start_index: end_index + 1]

        try:
            data = json.loads(json_string)
            stats_dict = data.get(aid, {})
            item['read_count'] = int(stats_dict.get('r', 0) or 0)
            item['comment_count'] = int(stats_dict.get('c', 0) or 0)
            item['like_count'] = int(stats_dict.get('d', 0) or 0)
            item['favorite_count'] = int(stats_dict.get('f', 0) or 0)
        except Exception:
            # 即便解析失败，也不影响静态数据入库
            item['read_count'] = 0
            item['comment_count'] = 0
            item['like_count'] = 0
            item['favorite_count'] = 0

        yield item
