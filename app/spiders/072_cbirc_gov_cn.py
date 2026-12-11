"""'国家金融监督管理总局'（'政策机构'）—— API-first 爬虫（JSON 接口聚合新闻）。

站点：'https://www.nfra.gov.cn/'（原 cbirc.gov.cn 域名 TLS 已断，已迁移到 nfra.gov.cn）
数据源：'https://www.nfra.gov.cn/cn/static/data/DocInfo/SelectItemAndDocByItemPId/data_itemId=914,pageSize=10.json'

「新闻资讯」栏目（itemId=914）下含 7 个子栏目（时政要闻/监管动态/政策解读/领导活动/
新闻发布会/新闻发布/图片新闻）。时政要闻是 gov.cn 外链转载；其余子栏目正文以 .doc/.pdf
附件形式提供（无本站 HTML 正文页）。本爬虫采集标题 / 发布时间 / 栏目 / 链接（外链或附件 URL），
正文按项目 schema 留空（附件需另行下载解析，不属 HTML 正文采集范围）。
"""
import json
import re
from datetime import datetime
from urllib.parse import urljoin

import scrapy

_API = ('https://www.nfra.gov.cn/cn/static/data/DocInfo/'
        'SelectItemAndDocByItemPId/data_itemId=914,pageSize=10.json')
_BASE = 'https://www.nfra.gov.cn'

_SPACE_RE = re.compile(r"\s+")
_TAG_RE = re.compile(r"<[^>]+>")


def _clean(value):
    return _SPACE_RE.sub(" ", str(value or "").replace(" ", " ")).strip()


class NfraGovCnSpider(scrapy.Spider):
    name = '072_cbirc_gov_cn'
    site_id = 'nfra.gov.cn'
    site_name = '国家金融监督管理总局'
    site_type = 'gov'
    language = 'zh-CN'
    source_title = '国家金融监督管理总局'
    source_name = '国家金融监督管理总局'
    source_category = '政策机构'
    source_site = 'https://www.nfra.gov.cn/'
    allowed_domains = ['nfra.gov.cn', 'www.nfra.gov.cn']
    entry_url = 'https://www.nfra.gov.cn/'
    section_urls = [
        'https://www.cbirc.gov.cn/',
        'https://www.nfra.gov.cn/',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=915&itemId=916',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=914&itemId=915&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=916&itemId=917&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=914&itemId=919&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=914&itemId=920&itemUrl=xinwenzixun/xinwenfabu.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=923&itemId=925&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=926&itemId=927&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=926&itemId=928&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=923&itemId=930&itemUrl=zhengwuxinxi/xingzhengxukebranch.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=923&itemId=931&itemUrl=zhengwuxinxi/xingzhengchufabranch.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=923&itemId=932&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=923&itemId=933&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=953&itemId=954&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=950&itemId=951&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4234&itemId=4235&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4234&itemId=4236&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4234&itemId=4237&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=963&itemId=966&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=963&itemId=964&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=963&itemId=967&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4097&itemId=4098&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4097&itemId=4099&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4097&itemId=4100&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4106&itemId=4107&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=960&itemId=970&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=960&itemId=4171&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=960&itemId=4217&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4229&itemId=4230&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4229&itemId=4231&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4229&itemId=4232&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4229&itemId=4233&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=4246&itemId=4248&itemUrl=ItemListRightList.html',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=923&itemId=4110&itemUrl=ItemListRightList.html&itemsubPId=930&itemsubPName=%E8%A1%8C%E6%94%BF%E8%AE%B8%E5%8F%AF',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=923&itemId=4291&itemUrl=ItemListRightList.html&itemsubPId=930&itemsubPName=%E8%A1%8C%E6%94%BF%E8%AE%B8%E5%8F%AF',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=923&itemId=4113&itemUrl=ItemListRightList.html&itemsubPId=931&itemsubPName=%E8%A1%8C%E6%94%BF%E5%A4%84%E7%BD%9A',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=923&itemId=4293&itemUrl=ItemListRightList.html&itemsubPId=931&itemsubPName=%E8%A1%8C%E6%94%BF%E5%A4%84%E7%BD%9A',
        'https://www.nfra.gov.cn/cn/view/pages/ItemList.html?itemPId=914&itemId=915',
    ]
    start_urls = [_API]
    strict_news_only = False
    target_content_types = ("application/json",)
    news_url_keywords = ('news', 'xw', 'zx', 'yw', 'tzgg', 'zwgk', 'gzyw', 'gzdt', 'xwzx')
    detail_url_patterns = ()
    exclude_url_patterns = ()

    custom_settings = {
        "SSRF_ALLOWED_HOSTS": ['nfra.gov.cn', '*.nfra.gov.cn'],
        "LOG_LEVEL": "INFO",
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

    def parse(self, response):
        try:
            data = response.json()
        except (ValueError, TypeError):
            return
        subs = data.get("data") or []
        for sub in subs:
            if not isinstance(sub, dict):
                continue
            section = _clean(sub.get("itemName"))
            for doc in sub.get("docInfoVOList") or []:
                if not isinstance(doc, dict):
                    continue
                item = self._build_item(doc, section)
                if item:
                    yield item

    def _build_item(self, doc, section):
        raw_title = _clean(doc.get("docSubtitle"))
        title = _TAG_RE.sub("", raw_title).strip()
        title = _SPACE_RE.sub(" ", title).strip()
        if not title:
            return None
        hrefs = re.findall(r"href='([^']+)'", raw_title)
        url = hrefs[0] if hrefs else ""
        if url and not url.startswith("http"):
            url = urljoin(_BASE, url)
        if not url:
            # 本站自有文章正文为 .doc/.pdf 附件，用 pdf 优先作为链接
            url = _clean(doc.get("pdfFileUrl") or doc.get("docFileUrl"))
            if url and not url.startswith("http"):
                url = urljoin(_BASE, url)
        return {
            "title": title[:300],
            "url": url,
            "content": "",
            "content_md": "",
            "summary": _clean(doc.get("docSummary")) or "",
            "images": [],
            "image_url": "",
            "publish_time": self._normalize_time(doc.get("publishDate")),
            "source": self.source_name,
            "source_site": self.source_site,
            "source_category": f"{self.source_category}·{section}",
            "domain": "nfra.gov.cn",
        }

    @staticmethod
    def _normalize_time(value):
        text = _clean(value)
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
            try:
                return datetime.strptime(text, fmt).strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
        return ""
