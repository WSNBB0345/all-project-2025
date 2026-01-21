import scrapy

class BlogItem(scrapy.Item):
    # 静态数据
    title = scrapy.Field()
    url = scrapy.Field()
    publish_time = scrapy.Field()
    content = scrapy.Field()
    tag = scrapy.Field()
    classification = scrapy.Field()

    # 动态数据
    read_count = scrapy.Field()
    comment_count = scrapy.Field()
    like_count = scrapy.Field()
    favorite_count = scrapy.Field()
