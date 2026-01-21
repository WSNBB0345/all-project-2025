"""
数据验证和清洗模块
"""
import re
import json
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from urllib.parse import urlparse

from crawler.config import config


class DataValidationError(Exception):
    """数据验证错误"""
    pass


class DataValidator:
    """数据验证器"""

    @staticmethod
    def validate_url(url: str) -> bool:
        """验证URL格式"""
        if not url or not isinstance(url, str):
            return False

        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False

    @staticmethod
    def validate_title(title: str) -> bool:
        """验证标题"""
        if not title or not isinstance(title, str):
            return False

        # 去除首尾空白
        title = title.strip()

        # 检查最小长度
        if len(title) < config.extraction.min_title_length:
            return False

        # 检查是否包含错误信息
        error_patterns = [
            r'404\s*not\s*found',
            r'页面不存在',
            r'error',
            r'访问异常'
        ]

        for pattern in error_patterns:
            if re.search(pattern, title, re.IGNORECASE):
                return False

        return True

    @staticmethod
    def validate_content(content: str) -> bool:
        """验证内容"""
        if not content or not isinstance(content, str):
            return False

        # 去除HTML标签和多余空白
        text = re.sub(r'<[^>]+>', '', content)
        text = re.sub(r'\s+', ' ', text).strip()

        # 检查最小长度
        if len(text) < config.extraction.min_content_length:
            return False

        # 检查是否为错误页面
        error_patterns = [
            r'404',
            r'页面不存在',
            r'访问异常',
            r'system error',
            r'网络错误'
        ]

        for pattern in error_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return False

        return True

    @staticmethod
    def validate_datetime(dt_str: str) -> Optional[datetime]:
        """验证并解析日期时间"""
        if not dt_str or not isinstance(dt_str, str):
            return None

        try:
            # 尝试ISO格式
            dt = datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
            return dt
        except ValueError:
            pass

        # 尝试其他常见格式
        date_formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y/%m/%d %H:%M:%S',
            '%Y-%m-%d',
            '%Y/%m/%d',
            '%Y年%m月%d日',
            '%m/%d/%Y',
            '%d/%m/%Y'
        ]

        for fmt in date_formats:
            try:
                dt = datetime.strptime(dt_str, fmt)
                return dt
            except ValueError:
                continue

        return None

    @staticmethod
    def validate_count(count_str: str, patterns: List[str]) -> int:
        """验证并提取数字（阅读数、评论数等）"""
        if not count_str or not isinstance(count_str, str):
            return 0

        count_str = str(count_str).strip()

        for pattern in patterns:
            match = re.search(pattern, count_str)
            if match:
                try:
                    return int(match.group(1))
                except (ValueError, IndexError):
                    continue

        # 尝试直接提取数字
        numbers = re.findall(r'\d+', count_str)
        if numbers:
            try:
                return int(numbers[0])
            except ValueError:
                pass

        return 0

    @staticmethod
    def validate_tags(tags: List[str]) -> List[str]:
        """验证并清洗标签"""
        if not tags:
            return []

        validated_tags = []
        for tag in tags:
            if not isinstance(tag, str):
                continue

            tag = tag.strip()
            if not tag:
                continue

            # 去除特殊字符
            tag = re.sub(r'[^\w\s\u4e00-\u9fff]', '', tag)
            if len(tag) > 0 and len(tag) <= 20:  # 限制标签长度
                validated_tags.append(tag)

        # 去重并限制数量
        unique_tags = list(dict.fromkeys(validated_tags))
        return unique_tags[:config.extraction.max_tags_count]

    @staticmethod
    def validate_categories(categories: List[str]) -> List[str]:
        """验证并清洗分类"""
        if not categories:
            return []

        validated_categories = []
        for category in categories:
            if not isinstance(category, str):
                continue

            category = category.strip()
            if not category:
                continue

            # 去除特殊字符
            category = re.sub(r'[^\w\s\u4e00-\u9fff]', '', category)
            if len(category) > 0 and len(category) <= 30:  # 限制分类长度
                validated_categories.append(category)

        # 去重并限制数量
        unique_categories = list(dict.fromkeys(validated_categories))
        return unique_categories[:config.extraction.max_categories_count]


class ItemCleaner:
    """数据清洗器"""

    @staticmethod
    def clean_text(text: str) -> str:
        """清洗文本内容"""
        if not text or not isinstance(text, str):
            return ""

        # 去除多余空白
        text = re.sub(r'\s+', ' ', text)

        # 去除首尾空白
        text = text.strip()

        return text

    @staticmethod
    def clean_html(html: str) -> str:
        """清洗HTML内容"""
        if not html or not isinstance(html, str):
            return ""

        # 去除script和style标签
        html = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', html, flags=re.DOTALL | re.IGNORECASE)

        # 去除注释
        html = re.sub(r'<!--.*?-->', '', html, flags=re.DOTALL)

        # 标准化空白字符
        html = re.sub(r'\s+', ' ', html)

        return html.strip()

    @staticmethod
    def normalize_author(author: str, default: str = None) -> str:
        """标准化作者信息"""
        if not author or not isinstance(author, str):
            return default or ""

        author = author.strip()

        # 使用配置中的默认作者
        if not author and default:
            return default

        return author


def validate_item(item: Dict[str, Any]) -> Dict[str, Any]:
    """验证并清洗整个item"""
    validator = DataValidator()
    cleaner = ItemCleaner()

    validated_item = {}

    # 验证和清洗必需字段
    title = cleaner.clean_text(item.get('title', ''))
    if not validator.validate_title(title):
        raise DataValidationError(f"Invalid title: {title}")
    validated_item['title'] = title

    url = item.get('url', '')
    if not validator.validate_url(url):
        raise DataValidationError(f"Invalid URL: {url}")
    validated_item['url'] = url

    # 验证和清洗可选字段
    content_html = cleaner.clean_html(item.get('content_html', ''))
    content_text = cleaner.clean_text(item.get('content_text', ''))

    if not validator.validate_content(content_text):
        raise DataValidationError(f"Invalid content: {content_text[:50]}...")

    validated_item['content_html'] = content_html
    validated_item['content_text'] = content_text

    # 验证时间
    publish_time = item.get('publish_time', '')
    validated_time = validator.validate_datetime(publish_time)
    if validated_time:
        validated_item['publish_time'] = validated_time.isoformat()
    else:
        validated_item['publish_time'] = datetime.utcnow().isoformat()

    # 验证作者
    author = cleaner.normalize_author(
        item.get('author', ''),
        config.spider.default_author
    )
    validated_item['author'] = author

    # 验证阅读数和评论数
    read_count = validator.validate_count(
        item.get('read_count', 0),
        config.extraction.read_count_patterns
    )
    validated_item['read_count'] = read_count

    comment_count = validator.validate_count(
        item.get('comment_count', 0),
        config.extraction.comment_count_patterns
    )
    validated_item['comment_count'] = comment_count

    # 验证标签和分类
    tags = validator.validate_tags(item.get('tags', []))
    validated_item['tags'] = tags

    categories = validator.validate_categories(item.get('categories', []))
    validated_item['categories'] = categories

    # 添加其他字段
    validated_item['source'] = item.get('source', 'sina_blog')
    validated_item['crawled_at'] = item.get('crawled_at', datetime.utcnow().isoformat())

    return validated_item