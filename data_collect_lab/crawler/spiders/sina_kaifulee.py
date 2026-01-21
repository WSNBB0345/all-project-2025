import re
import time
import scrapy
from urllib.parse import urljoin
from datetime import datetime
from dateutil import parser as dtparser

from crawler.items import ArticleItem
from crawler.config import config
from crawler.validators import validate_item, DataValidationError


class SinaKaifuLeeSpider(scrapy.Spider):
    """
    抓取：李开复新浪博客 http://blog.sina.com.cn/kaifulee

    抓取逻辑：
    1) 列表页分页：?page=1..N（按需增大）
    2) 列表提取文章链接（/s/blog_*.html），进入详情页
    3) 详情页抽取：标题、时间、作者、正文、标签、分类、阅读数、评论数
    4) 自动停止：抓够 max_items（默认 120）后自然不再继续请求
    5) 数据验证和清洗：确保数据质量
    """
    name = config.spider.name
    allowed_domains = config.spider.allowed_domains
    base_url = config.spider.base_url

    def __init__(self, max_items=None, max_pages=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_items = int(max_items) if max_items else config.spider.default_max_items
        self.max_pages = int(max_pages) if max_pages else config.spider.default_max_pages
        self.count = 0
        self.errors = 0
        self.start_time = None

    def start_requests(self):
        self.start_time = time.time()
        self.logger.info(f"Starting spider: {self.name}")
        self.logger.info(f"Target: {self.max_items} items, max pages: {self.max_pages}")

        # 从第一页开始，parse_list 会按需请求下一页，直到达到 max_items 或 max_pages
        url = f"{self.base_url}?page=1"
        yield scrapy.Request(
            url,
            callback=self.parse_list,
            meta={'page': 1},
            errback=self.handle_error
        )

    def parse_list(self, response):
        """解析列表页"""
        if self.count >= self.max_items:
            self.logger.info(f"Reached target of {self.max_items} items, stopping")
            return

        # 检查响应状态
        if response.status != 200:
            self.logger.warning(f"List page returned status {response.status}: {response.url}")
            return

        # 匹配详情链接：使用配置中的模式
        hrefs = set(response.css('a::attr(href)').re(config.selectors.detail_link_pattern))
        self.logger.info(f"Found {len(hrefs)} detail links on page {response.meta.get('page', 1)}")

        for href in hrefs:
            if self.count >= self.max_items:
                break

            url = urljoin(response.url, href)
            yield scrapy.Request(
                url,
                callback=self.parse_detail,
                meta={'list_page': response.meta.get('page', 1)},
                errback=self.handle_error
            )

        # 尝试请求下一页
        current_page = response.meta.get('page', 1)
        if self.count < self.max_items and current_page < self.max_pages:
            next_page = current_page + 1
            next_url = f"{self.base_url}?page={next_page}"
            self.logger.info(f"Requesting next list page: {next_url} (progress: {self.count}/{self.max_items})")
            yield scrapy.Request(
                next_url,
                callback=self.parse_list,
                meta={'page': next_page},
                errback=self.handle_error
            )

    def handle_error(self, failure):
        """处理请求��误"""
        self.errors += 1
        request = failure.request
        self.logger.error(f"Request failed: {request.url} - {failure.value}")

        # 统计进度
        self._log_progress()

    def _log_progress(self):
        """记录爬取进度"""
        if self.start_time:
            elapsed = time.time() - self.start_time
            rate = self.count / elapsed * 60 if elapsed > 0 else 0
            self.logger.info(
                f"Progress: {self.count}/{self.max_items} items, "
                f"{rate:.1f} items/min, {self.errors} errors"
            )

    def parse_detail(self, response):
        """解析详情页"""
        if self.count >= self.max_items:
            return

        # 检查响应状态
        if response.status != 200:
            self.logger.warning(f"Detail page returned status {response.status}: {response.url}")
            return

        # 检查内容长度（可能是错误页面）
        if len(response.text) < 500:
            self.logger.warning(f"Response too short: {len(response.text)} chars - {response.url}")
            return

        try:
            # 使用Scrapy选择器提取数据
            title = self._extract_title(response)
            if not title:
                self.logger.warning(f"No title found: {response.url}")
                return

            author = self._extract_author(response)
            publish_time = self._extract_publish_time(response)
            content_html, content_text = self._extract_content(response)
            tags = self._extract_tags(response)
            categories = self._extract_categories(response)
            read_count, comment_count = self._extract_counts(response)

            # 构建原始item数据
            raw_item = {
                'title': title,
                'publish_time': publish_time,
                'author': author,
                'url': response.url,
                'tags': tags,
                'categories': categories,
                'read_count': read_count,
                'comment_count': comment_count,
                'content_html': content_html,
                'content_text': content_text,
                'source': 'sina_blog',
                'crawled_at': datetime.utcnow().isoformat(),
            }

            # 验证和清洗数据
            try:
                validated_item = validate_item(raw_item)
                self.count += 1

                # 定期记录进度
                if self.count % 10 == 0:
                    self._log_progress()

                yield ArticleItem(**validated_item)

            except DataValidationError as e:
                self.logger.warning(f"Data validation failed for {response.url}: {e}")
                return

        except Exception as e:
            self.logger.error(f"Parse error for {response.url}: {e}")
            self.errors += 1
            return

    def _extract_title(self, response) -> str:
        """提取标题"""
        for selector in config.selectors.title_selectors:
            title = response.css(f"{selector}::text").get()
            if title and title.strip():
                return title.strip()

        # 最后尝试页面标题
        page_title = response.css('title::text').get()
        if page_title:
            return page_title.strip()

        return ""

    def _extract_author(self, response) -> str:
        """提取作者"""
        # 尝试从页面内容中提取作者信息
        page_text = response.get_text()
        match = re.search(config.extraction.author_pattern, page_text)
        if match:
            return match.group(1).strip()

        # 返回默认作者
        return config.spider.default_author

    def _extract_publish_time(self, response) -> str:
        """提取发表时间"""
        candidates = []

        # 从选择器中提取时间
        for selector in config.selectors.time_selectors:
            time_text = response.css(f"{selector}::text").get()
            if time_text and time_text.strip():
                candidates.append(time_text.strip())

        # 从meta标签中提取时间
        for selector in config.selectors.time_meta_selectors:
            time_content = response.css(f"{selector}::attr(content)").get()
            if time_content and time_content.strip():
                candidates.append(time_content.strip())

        # 尝试解析时间
        for candidate in candidates:
            try:
                dt = dtparser.parse(candidate, fuzzy=True)
                return dt.isoformat()
            except Exception:
                continue

        # 如果无法解析，返回当前时间
        return datetime.utcnow().isoformat()

    def _extract_content(self, response) -> tuple:
        """提取正文内容"""
        content_html = ""
        content_text = ""

        # 查找内容容器
        for selector in config.selectors.content_selectors:
            container = response.css(selector)
            if container:
                # 移除不需要的元素
                for remove_sel in config.selectors.remove_selectors:
                    container.css(remove_sel).remove()

                content_html = container.get()
                content_text = container.get_text("\n", strip=True)
                break

        # 如果没有找到容器，使用整个body
        if not content_html:
            body = response.css('body')
            if body:
                content_html = body.get()
                content_text = body.get_text("\n", strip=True)

        return content_html, content_text

    def _extract_tags(self, response) -> list:
        """提取标签"""
        tags = []
        for selector in config.selectors.tag_selectors:
            for tag in response.css(f"{selector}::text").getall():
                tag = tag.strip()
                if tag:
                    tags.append(tag)

        return tags

    def _extract_categories(self, response) -> list:
        """提取分类"""
        categories = []
        for selector in config.selectors.category_selectors:
            for category in response.css(f"{selector}::text").getall():
                category = category.strip()
                if category:
                    categories.append(category)

        return categories

    def _extract_counts(self, response) -> tuple:
        """提取阅读数和评论数"""
        page_text = response.get_text()

        read_count = 0
        for pattern in config.extraction.read_count_patterns:
            match = re.search(pattern, page_text)
            if match:
                try:
                    read_count = int(match.group(1))
                    break
                except (ValueError, IndexError):
                    continue

        comment_count = 0
        for pattern in config.extraction.comment_count_patterns:
            match = re.search(pattern, page_text)
            if match:
                try:
                    comment_count = int(match.group(1))
                    break
                except (ValueError, IndexError):
                    continue

        return read_count, comment_count
