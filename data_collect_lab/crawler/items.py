import scrapy

class ArticleItem(scrapy.Item):
    title = scrapy.Field()
    publish_time = scrapy.Field()
    author = scrapy.Field()
    url = scrapy.Field()
    tags = scrapy.Field()         # list[str]
    categories = scrapy.Field()   # list[str]
    read_count = scrapy.Field()
    comment_count = scrapy.Field()
    content_html = scrapy.Field()
    content_text = scrapy.Field()
    source = scrapy.Field()       # e.g., 'sina_blog'
    crawled_at = scrapy.Field()
