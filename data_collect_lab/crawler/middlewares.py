from scrapy import signals
import random
import time
import logging

from crawler.config import config

# 扩展User-Agent列表，提供更多样化的选择
UA_LIST = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0",
]

class RandomUserAgentMiddleware:
    """随机User-Agent中间件"""
    def process_request(self, request, spider):
        request.headers['User-Agent'] = random.choice(UA_LIST)
        return None


class RequestLoggingMiddleware:
    """请求日志中间件"""
    def __init__(self, logger_level=logging.INFO):
        self.logger_level = logger_level
        self.request_count = 0

    @classmethod
    def from_crawler(cls, crawler):
        settings = crawler.settings
        logger_level = getattr(logging, settings.get('REQUEST_LOG_LEVEL', 'INFO'))
        middleware = cls(logger_level)

        crawler.signals.connect(middleware.spider_opened, signal=signals.spider_opened)
        return middleware

    def spider_opened(self, spider):
        spider.logger.info("Request logging middleware enabled")

    def process_request(self, request, spider):
        self.request_count += 1
        if self.request_count % 100 == 0:  # 每100个请求记录一次
            spider.logger.info(f"Processed {self.request_count} requests")
        return None

    def process_response(self, request, response, spider):
        if response.status >= 400:
            spider.logger.warning(
                f"HTTP {response.status} for {request.url} "
                f"(request #{self.request_count})"
            )
        return response


class RetryMiddleware:
    """重试中间件 - 增强版"""
    def __init__(self, retry_times=None, retry_http_codes=None):
        self.retry_times = retry_times or config.spider.retry_times
        self.retry_http_codes = retry_http_codes or config.spider.retry_http_codes
        self.max_retry_times = max(self.retry_times, 3)

    @classmethod
    def from_crawler(cls, crawler):
        settings = crawler.settings
        retry_times = settings.getint('RETRY_TIMES')
        retry_http_codes = settings.getlist('RETRY_HTTP_CODES')
        middleware = cls(retry_times, retry_http_codes)

        crawler.signals.connect(middleware.spider_opened, signal=signals.spider_opened)
        return middleware

    def spider_opened(self, spider):
        spider.logger.info(f"Retry middleware enabled: {self.retry_times} retries, codes: {self.retry_http_codes}")

    def process_response(self, request, response, spider):
        if response.status in self.retry_http_codes:
            reason = f'response status {response.status}'
            return self._retry(request, reason, spider) or response
        return response

    def process_exception(self, request, exception, spider):
        if isinstance(exception, (TimeoutError, ConnectionError)):
            reason = f'exception {type(exception).__name__}'
            return self._retry(request, reason, spider)

    def _retry(self, request, reason, spider):
        retries = request.meta.get('retry_times', 0) + 1

        if retries <= self.max_retry_times:
            spider.logger.debug(f"Retrying {request.url} (failed {retries} times): {reason}")
            retryreq = request.copy()
            retryreq.meta['retry_times'] = retries
            retryreq.dont_filter = True
            return retryreq
        else:
            spider.logger.error(f"Gave up retrying {request.url} after {retries} attempts: {reason}")


class CrawlerSpiderMiddleware:
    """默认爬虫中间件"""
    @classmethod
    def from_crawler(cls, crawler):
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s

    def spider_opened(self, spider):
        spider.logger.info("Spider opened: %s", spider.name)
