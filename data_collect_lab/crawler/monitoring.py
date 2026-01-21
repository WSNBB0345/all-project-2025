"""
监控和统计模块
"""
import time
import logging
from scrapy import signals
from scrapy.exceptions import NotConfigured
from scrapy.statscollectors import MemoryStatsCollector


class SpiderMonitor:
    """爬虫监控器"""

    def __init__(self):
        self.start_time = None
        self.items_scraped = 0
        self.items_dropped = 0
        self.responses_received = 0
        self.responses_failed = 0

    @classmethod
    def from_crawler(cls, crawler):
        """从crawler创建监控器实例"""
        monitor = cls()

        # 连接信号
        crawler.signals.connect(monitor.spider_opened, signal=signals.spider_opened)
        crawler.signals.connect(monitor.spider_closed, signal=signals.spider_closed)
        crawler.signals.connect(monitor.item_scraped, signal=signals.item_scraped)
        crawler.signals.connect(monitor.item_dropped, signal=signals.item_dropped)
        crawler.signals.connect(monitor.response_received, signal=signals.response_received)
        crawler.signals.connect(monitor.response_failed, signal=signals.response_failed)

        return monitor

    def spider_opened(self, spider):
        """爬虫开始时调用"""
        self.start_time = time.time()
        spider.logger.info(f"Spider {spider.name} started monitoring")

        # 定期输出统计信息
        spider.crawler.signals.connect(
            self._log_periodic_stats,
            signal=signals.spider_idle
        )

    def spider_closed(self, spider, reason):
        """爬虫结束时调用"""
        if self.start_time:
            elapsed = time.time() - self.start_time
            self._log_final_stats(spider, elapsed, reason)

    def item_scraped(self, item, response, spider):
        """成功抓取item时调用"""
        self.items_scraped += 1

        # 每50个item输出一次进度
        if self.items_scraped % 50 == 0:
            self._log_progress_stats(spider)

    def item_dropped(self, item, response, exception, spider):
        """item被丢弃时调用"""
        self.items_dropped += 1
        spider.logger.debug(f"Item dropped: {exception}")

    def response_received(self, response, request, spider):
        """收到响应时调用"""
        self.responses_received += 1

    def response_failed(self, failure, request, spider):
        """响应失败时调用"""
        self.responses_failed += 1

    def _log_progress_stats(self, spider):
        """输出进度统计"""
        if self.start_time:
            elapsed = time.time() - self.start_time
            rate = self.items_scraped / elapsed * 60 if elapsed > 0 else 0

            spider.logger.info(
                f"Progress: {self.items_scraped} items scraped, "
                f"{rate:.1f} items/min, "
                f"{self.responses_failed} failed responses"
            )

    def _log_final_stats(self, spider, elapsed, reason):
        """输出最终统计"""
        if elapsed > 0:
            items_rate = self.items_scraped / elapsed
            responses_rate = self.responses_received / elapsed
        else:
            items_rate = responses_rate = 0

        spider.logger.info(
            f"Spider {spider.name} finished. Reason: {reason}\n"
            f"  Total time: {elapsed:.2f} seconds\n"
            f"  Items scraped: {self.items_scraped} ({items_rate:.2f} items/sec)\n"
            f"  Items dropped: {self.items_dropped}\n"
            f"  Responses received: {self.responses_received} ({responses_rate:.2f} resp/sec)\n"
            f"  Responses failed: {self.responses_failed}"
        )

    def _log_periodic_stats(self, spider):
        """定期输出统计信息"""
        self._log_progress_stats(spider)


class EnhancedStatsCollector(MemoryStatsCollector):
    """增强的统计收集器"""

    def __init__(self, crawler):
        super().__init__(crawler)
        self.start_time = None

    def open_spider(self, spider):
        super().open_spider(spider)
        self.start_time = time.time()
        spider.logger.info("Enhanced stats collector initialized")

    def close_spider(self, spider):
        """关闭爬虫时输出详细统计"""
        if self.start_time:
            elapsed = time.time() - self.start_time

            # 获取关键统计指标
            stats = self.get_stats()

            spider.logger.info(
                f"Detailed Statistics for {spider.name}:\n"
                f"  Execution time: {elapsed:.2f}s\n"
                f"  Items scraped: {stats.get('item_scraped_count', 0)}\n"
                f"  Items dropped: {stats.get('item_dropped_count', 0)}\n"
                f"  Response status counts: {self._get_status_counts(stats)}\n"
                f"  Downloader exceptions: {stats.get('downloader/exception_count', 0)}\n"
                f"  Retry count: {stats.get('retry/count', 0)}"
            )

        super().close_spider(spider)

    def _get_status_counts(self, stats):
        """获取响应状态码统计"""
        status_counts = {}
        for key, value in stats.items():
            if key.startswith('downloader/response_status_count/'):
                status_code = key.split('/')[-1]
                status_counts[status_code] = value
        return status_counts


class PerformanceMonitor:
    """性能监控器"""

    def __init__(self, max_memory_usage_mb=500, max_cpu_percent=80):
        self.max_memory_usage_mb = max_memory_usage_mb
        self.max_cpu_percent = max_cpu_percent
        self.warning_threshold = 0.8  # 80%阈值发出警告

    @classmethod
    def from_crawler(cls, crawler):
        monitor = cls(
            max_memory_usage_mb=crawler.settings.getint('MAX_MEMORY_USAGE_MB', 500),
            max_cpu_percent=crawler.settings.getint('MAX_CPU_PERCENT', 80)
        )

        crawler.signals.connect(monitor.spider_opened, signal=signals.spider_opened)
        crawler.signals.connect(monitor.spider_closed, signal=signals.spider_closed)

        return monitor

    def spider_opened(self, spider):
        """开始监控"""
        spider.logger.info("Performance monitoring started")

        # 定期检查性能指标
        spider.crawler.signals.connect(
            self._check_performance,
            signal=signals.spider_idle
        )

    def spider_closed(self, spider):
        """停止监控"""
        spider.logger.info("Performance monitoring stopped")

    def _check_performance(self, spider):
        """检查性能指标"""
        try:
            import psutil

            # 检查内存使用
            process = psutil.Process()
            memory_mb = process.memory_info().rss / 1024 / 1024

            if memory_mb > self.max_memory_usage_mb * self.warning_threshold:
                spider.logger.warning(
                    f"High memory usage detected: {memory_mb:.1f}MB "
                    f"(threshold: {self.max_memory_usage_mb}MB)"
                )

            # 检查CPU使用率
            cpu_percent = process.cpu_percent()
            if cpu_percent > self.max_cpu_percent * self.warning_threshold:
                spider.logger.warning(
                    f"High CPU usage detected: {cpu_percent:.1f}% "
                    f"(threshold: {self.max_cpu_percent}%)"
                )

        except ImportError:
            spider.logger.debug("psutil not available for performance monitoring")
        except Exception as e:
            spider.logger.error(f"Performance monitoring error: {e}")


def setup_monitoring(crawler):
    """设置监控功能"""
    # 启用增强统计收集器
    if crawler.settings.getbool('ENABLE_ENHANCED_STATS', True):
        crawler.stats = EnhancedStatsCollector(crawler)

    # 启用爬虫监控
    if crawler.settings.getbool('ENABLE_SPIDER_MONITOR', True):
        SpiderMonitor.from_crawler(crawler)

    # 启用性能监控
    if crawler.settings.getbool('ENABLE_PERFORMANCE_MONITOR', False):
        PerformanceMonitor.from_crawler(crawler)