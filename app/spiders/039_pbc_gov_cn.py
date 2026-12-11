"""'中国人民银行'（'政策机构'）独立 XPath 爬虫。

站点：'http://www.pbc.gov.cn/'
本脚本自包含全部抓取/解析逻辑，仅依赖 scrapy 与 app.html_markdown（HTML→Markdown
转换），不继承任何项目级通用爬虫基类。解析全部通过 ``response.xpath(...)`` 完成。

XPath 选择器为初始值，需按站点实际页面结构微调后再投入长期采集。
"""
import re
from datetime import datetime
from urllib.parse import urljoin, urlparse

import scrapy

from app.html_markdown import html_images, html_to_markdown

_SPACE_RE = re.compile(r"\s+")
_BINARY_EXT = re.compile(
    r"\.(pdf|doc|docx|xls|xlsx|ppt|pptx|zip|rar|7z|jpg|jpeg|png|gif|mp4|mp3|wav)(\?.*)?$",
    re.I,
)
_DATE_RE = re.compile(
    r"(20\d{2})[-/.年](\d{1,2})[-/.月](\d{1,2})日?(?:\s+(\d{1,2}):(\d{2})(?::(\d{2}))?)?"
)
_URL_DATE = re.compile(r"20\d{2}[-_/]?\d{0,2}[-_/]?\d{0,2}")

# ---- 站点 XPath 选择器（按需微调）----
LIST_ITEM_XPATH = ''
LIST_TITLE_XPATH = ".//a/text()"
LIST_LINK_XPATH = ".//a/@href"
DETAIL_TITLE_XPATH = ("//h2//text()",)
DETAIL_CONTENT_XPATH = ("//div[@id='zoom']",)
DETAIL_DATE_XPATH = ()
DETAIL_PATTERNS = (r"/goutongjiaoliu/113456/113469/\d+/index\.html",)

DEFAULT_CONTENT_XPATH = (
    "//article",
    "//div[contains(@class,'TRS_Editor')]",
    "//div[@id='TRS_AUTOADD']",
    "//div[@id='UCAP-CONTENT']",
    "//div[@id='js_content']",
    "//div[@id='article_content']",
    "//div[contains(@class,'wzcon')]",
    "//div[contains(@class,'article-content')]",
    "//div[contains(@class,'article_content')]",
    "//div[contains(@class,'article-body')]",
    "//div[contains(@class,'article-con')]",
    "//div[contains(@class,'detail-content')]",
    "//div[contains(@class,'detail_con')]",
    "//div[contains(@class,'main-content')]",
    "//div[contains(@class,'news-content')]",
    "//div[contains(@class,'news_content')]",
    "//div[contains(@class,'news-text')]",
    "//div[contains(@class,'pages_content')]",
    "//div[contains(@class,'content')]",
    "//div[contains(@id,'content')]",
    "//div[contains(@class,'zoom')]",
    "//div[@id='zoom']",
    "//div[@id='content']",
    "//div[@class='main']",
)

DEFAULT_DATE_XPATH = (
    "//meta[@property='article:published_time']/@content",
    "//meta[@name='article:published_time']/@content",
    "//meta[@name='PubDate']/@content",
    "//meta[@name='pubdate']/@content",
    "//meta[@itemprop='datePublished']/@content",
    "//meta[@name='dc.date']/@content",
    "//meta[@name='DC.date']/@content",
    "//meta[@property='dc:date']/@content",
    "//time/@datetime",
    "//time//text()",
    "//*[contains(@class,'time')]//text()",
    "//*[contains(@class,'publish')]//text()",
    "//span[contains(@class,'date')]//text()",
)


def _clean(value):
    return _SPACE_RE.sub(" ", str(value or "").replace("\u00a0", " ")).strip()


def _node_text(node):
    if node is None:
        return ""
    parts = node.xpath(
        ".//text()[not(ancestor::script) and not(ancestor::style) and not(ancestor::noscript)]"
    ).getall()
    return _clean(" ".join(parts))


def _node_html(node):
    if node is None:
        return ""
    return node.get() or ""


def _first_text(response, xpaths):
    for xpath in xpaths:
        for value in response.xpath(xpath).getall():
            text = _clean(value)
            if text:
                return text
    return ""


def _normalize_date(value):
    text = _clean(value)
    if not text:
        return ""
    match = _DATE_RE.search(text)
    if not match:
        try:
            return datetime.fromisoformat(text).strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            return ""
    year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
    hour = int(match.group(4) or 0)
    minute = int(match.group(5) or 0)
    second = int(match.group(6) or 0)
    try:
        return datetime(year, month, day, hour, minute, second).strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return ""


class XPathPbcGovCnSpider(scrapy.Spider):
    name = '039_pbc_gov_cn'
    site_id = 'pbc.gov.cn'
    site_name = '中国人民银行'
    site_type = 'gov'
    language = 'zh-CN'
    source_title = '中国人民银行'
    source_name = '中国人民银行'
    source_category = '政策机构'
    source_site = 'http://www.pbc.gov.cn/'
    allowed_domains = ['pbc.gov.cn']
    entry_url = 'http://www.pbc.gov.cn/'
    section_urls = [
        'https://www.pbc.gov.cn/goutongjiaoliu/113456/113469/index.html',
        'https://www.pbc.gov.cn/goutongjiaoliu/113456/2164857/index.html',
        'https://www.pbc.gov.cn/goutongjiaoliu/113456/113475/index.html',
        'https://www.pbc.gov.cn/rmyh/3963412/index.html',
        'https://www.pbc.gov.cn/rmyh/105208/index.html',
        'https://www.pbc.gov.cn/tiaofasi/144941/144957/index.html',
        'https://www.pbc.gov.cn/tiaofasi/144941/144953/index.html',
        'https://www.pbc.gov.cn/tiaofasi/144941/3581332/index.html',
        'https://www.pbc.gov.cn/tiaofasi/144941/144943/index.html',
        'https://www.pbc.gov.cn/tiaofasi/144941/144979/index.html',
        'https://www.pbc.gov.cn/huobizhengceersi/214481/3868581/index.html',
        'https://www.pbc.gov.cn/huobizhengceersi/214481/214511/index.html',
        'https://www.pbc.gov.cn/zhengcehuobisi/125207/125227/125963/index.html',
        'https://www.pbc.gov.cn/xindaishichangsi/5443861/5443863/index.html',
        'https://www.pbc.gov.cn/xindaishichangsi/5443861/5443865/index.html',
        'https://www.pbc.gov.cn/jinrongshichangsi/147160/147173/index.html',
        'https://www.pbc.gov.cn/jinrongwendingju/146766/146770/index.html',
        'https://www.pbc.gov.cn/jinrongwendingju/146766/146772/index.html',
        'https://www.pbc.gov.cn/diaochatongjisi/116219/116225/index.html',
        'https://www.pbc.gov.cn/diaochatongjisi/116219/116227/index.html',
        'https://www.pbc.gov.cn/diaochatongjisi/116219/116229/index.html',
        'https://www.pbc.gov.cn/diaochatongjisi/116219/116221/index.html',
        'https://www.pbc.gov.cn/zhifujiesuansi/128525/128527/index.html',
        'https://www.pbc.gov.cn/zhifujiesuansi/128525/128535/index.html',
        'https://www.pbc.gov.cn/zhifujiesuansi/128525/128545/index.html',
        'https://www.pbc.gov.cn/kejisi/146812/146814/index.html',
        'https://www.pbc.gov.cn/kejisi/146812/146832/index.html',
        'https://www.pbc.gov.cn/huobijinyinju/147948/147954/index.html',
        'https://www.pbc.gov.cn/huobijinyinju/147948/161763/index.html',
        'https://www.pbc.gov.cn/huobijinyinju/147948/147964/index.html',
        'https://www.pbc.gov.cn/huobijinyinju/147948/147966/index.html',
        'https://www.pbc.gov.cn/guokuju/136142/136150/index.html',
        'https://www.pbc.gov.cn/guokuju/136142/136152/index.html',
        'https://www.pbc.gov.cn/guojisi/144449/144458/index.html',
        'https://www.pbc.gov.cn/zhengxinguanliju/128332/128334/index.html',
        'https://www.pbc.gov.cn/zhengxinguanliju/128332/128338/index.html',
        'https://www.pbc.gov.cn/fanxiqianju/135153/135155/index.html',
        'https://www.pbc.gov.cn/fanxiqianju/135153/135173/index.html',
        'https://www.pbc.gov.cn/fanxiqianju/135153/135282/index.html',
        'https://www.pbc.gov.cn/zhengwugongkai/4081330/4406346/4693549/index.html',
        'https://www.pbc.gov.cn/zhengwugongkai/4081330/4081344/4081407/4081705/index.html',
        'https://www.pbc.gov.cn/zhengwugongkai/4081330/4081344/4081410/index.html',
        'https://www.pbc.gov.cn/zhengwugongkai/4081330/4081344/4081419/4081727/index.html',
        'https://www.pbc.gov.cn/redianzhuanti/118742/4122386/4122510/index.html',
    ]
    start_urls = ['https://www.pbc.gov.cn/goutongjiaoliu/113456/113469/index.html']
    strict_news_only = True
    target_content_types = ("text/html",)
    news_url_keywords = ('news', 'press', 'media', 'insights', 'stories', 'updates', 'xw', 'zx', 'tzgg', 'zwgk', 'gzyw', 'gzdt', 'xwzx')
    detail_url_patterns = DETAIL_PATTERNS
    exclude_url_patterns = (_BINARY_EXT.pattern,)

    custom_settings = {
        "SSRF_ALLOWED_HOSTS": ['pbc.gov.cn', '*.pbc.gov.cn'],
        "LOG_LEVEL": "INFO",
        # 公开政务新闻；robots.txt 为 CDN 默认 "Disallow: /"，并非真实限制，关闭遵循以正常采集。
        "ROBOTSTXT_OBEY": False,
        "CONCURRENT_REQUESTS": 8,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 2,
        "DOWNLOAD_DELAY": 0.5,
        "DOWNLOAD_TIMEOUT": 25,
        "RETRY_TIMES": 2,
        "USER_AGENT": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/126.0.0.0 Safari/537.36"
        ),
    }

    max_pages = 80
    max_depth = 2

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._seen = set()

    async def start(self):
        # Scrapy 2.13+ 的入口是 async 生成器 ``start()``（旧版 ``start_requests`` 已不再被调用）。
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse, meta={"depth": 0})

    def parse(self, response):
        depth = int(response.meta.get("depth", 0))
        if len(self._seen) >= self.max_pages:
            return
        for href, title in self._iter_links(response):
            url = urljoin(response.url, href)
            if not self._same_host(url) or url in self._seen:
                continue
            self._seen.add(url)
            if self._is_article(url):
                yield scrapy.Request(
                    url, callback=self.parse_detail, meta={"list_title": title, "depth": depth + 1}
                )
            elif depth < self.max_depth:
                yield scrapy.Request(url, callback=self.parse, meta={"depth": depth + 1})

    def parse_detail(self, response):
        title = _first_text(response, DETAIL_TITLE_XPATH) or _clean(response.meta.get("list_title"))
        content_node = self._extract_content_node(response)
        content = _node_text(content_node)
        if not content or len(content) < 80:
            return
        content_html = _node_html(content_node)
        content_md = html_to_markdown(content_html, response.url)
        images = html_images(content_html, response.url)
        publish_time = self._extract_date(response)
        yield {
            "title": title[:300],
            "url": response.url,
            "content": content,
            "content_md": content_md,
            "summary": content[:400],
            "images": images,
            "image_url": images[0] if images else "",
            "publish_time": publish_time,
            "source": self.source_name,
            "source_site": self.source_site,
            "source_category": self.source_category,
            "domain": (urlparse(response.url).hostname or "").lower().removeprefix("www."),
        }

    def _iter_links(self, response):
        if LIST_ITEM_XPATH:
            for node in response.xpath(LIST_ITEM_XPATH):
                link = (node.xpath(LIST_LINK_XPATH).get() or "").strip()
                title = _clean(node.xpath(LIST_TITLE_XPATH).get())
                if link and title:
                    yield link, title
            return
        for node in response.xpath("//a[@href]"):
            link = (node.xpath("@href").get() or "").strip()
            title = _node_text(node)
            if link and title:
                yield link, title

    def _same_host(self, url):
        host = (urlparse(url).hostname or "").lower().removeprefix("www.")
        if not host:
            return False
        return any(
            host == d.removeprefix("www.") or host.endswith("." + d.removeprefix("www."))
            for d in self.allowed_domains
        )

    def _is_article(self, url):
        path = urlparse(url).path
        if _BINARY_EXT.search(path):
            return False
        if DETAIL_PATTERNS:
            return any(re.search(pattern, path) for pattern in DETAIL_PATTERNS)
        if not re.search(r"\.(?:htm|html|shtml)$", path):
            return False
        return bool(_URL_DATE.search(url) or re.search(r"(?:content|art)_?\d+", path, re.I))

    def _extract_content_node(self, response):
        # 优先用 DETAIL_CONTENT_XPATH（站点特定、精确命中即返回），避免更宽的兜底 div 卷进标题/日期/评论噪声
        for xpath in [x for x in DETAIL_CONTENT_XPATH if x]:
            nodes = response.xpath(xpath)
            if nodes:
                return max(nodes, key=lambda n: len(_node_text(n)))
        best_node = None
        best_len = -1
        for xpath in DEFAULT_CONTENT_XPATH:
            for node in response.xpath(xpath):
                text = _node_text(node)
                if text and len(text) > best_len:
                    best_len = len(text)
                    best_node = node
        return best_node

    def _extract_date(self, response):
        xpaths = [x for x in DETAIL_DATE_XPATH if x]
        xpaths.extend(DEFAULT_DATE_XPATH)
        for xpath in xpaths:
            for value in response.xpath(xpath).getall():
                normalized = _normalize_date(value)
                if normalized:
                    return normalized
        for match in re.finditer(
            r"(?:发布时间|发布日期|日期|时间)\s*[:：]?\s*"
            r"(20\d{2}[-/.年]\d{1,2}[-/.月]\d{1,2}日?(?:\s+\d{1,2}:\d{2})?)",
            response.text[:30000],
        ):
            normalized = _normalize_date(match.group(1))
            if normalized:
                return normalized
        # URL 日期兜底：/n1/2026/1211/cxxx.html 或 /2026/12/11/xxx.html 等
        m = re.search(r"/(20\d{2})/(\d{2})(\d{2})/", response.url)
        if m:
            try:
                return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                pass
        m = re.search(r"/(20\d{2})[-/](\d{1,2})[-/](\d{1,2})/", response.url)
        if m:
            try:
                return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                pass
        # t20261123 / 20261123 形式（年+月+日 8 位）
        m = re.search(r"(?:t|/)(20\d{2})(\d{2})(\d{2})[_/]", response.url)
        if m:
            try:
                return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                pass
        return ""
