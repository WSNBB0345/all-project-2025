import csv

class BlogCsvPipeline:
    def open_spider(self, spider):
        self.filepath = "kaifu.csv"
        # Excel 友好：utf-8-sig
        self.f = open(self.filepath, mode="w", encoding="utf-8-sig", newline="")
        self.writer = csv.writer(self.f)
        self.writer.writerow([
            "title","tag","classification","url","publish_time",
            "read_count","comment_count","like_count","favorite_count","content"
        ])

    def close_spider(self, spider):
        if hasattr(self, "f") and not self.f.closed:
            self.f.close()

    def process_item(self, item, spider):
        row = [
            item.get('title', ''),
            item.get('tag', ''),
            item.get('classification', ''),
            item.get('url', ''),
            item.get('publish_time', ''),
            item.get('read_count', 0),
            item.get('comment_count', 0),
            item.get('like_count', 0),
            item.get('favorite_count', 0),
            (item.get('content', '') or '').replace('\r', '').replace('\0', '')
        ]
        self.writer.writerow(row)
        return item
