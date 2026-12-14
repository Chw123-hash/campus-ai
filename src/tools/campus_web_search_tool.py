"""校园联网搜索工具。

优先通过 SearchClient（平台托管）检索全网公开信息；当平台搜索不可用
（如独立部署场景）时，自动降级依次尝试多个免费公开搜索源
（DuckDuckGo HTML / Bing / Baidu），保证联网搜索能力在独立部署下仍可用。

搜索范围不局限于学校官网，可涵盖新闻媒体报道、社交平台讨论、校园论坛、
生活攻略、就业与升学数据、政策解读等全网公开信息。
"""
import html
import os
import re
import urllib.parse
import urllib.request
from langchain.tools import tool
from coze_coding_dev_sdk import SearchClient
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# 单次搜索返回的网页结果数量
WEB_COUNT = 6
# 免费搜索降级时单源最多取多少条
FREE_MAX = 5
# 自动抓取正文的链接上限（抓太多会拖慢响应）
PAGE_FETCH_LIMIT = 2
# 单页正文最多保留多少字符
PAGE_MAX_CHARS = 3000
# 抓取单页超时（秒）
FETCH_TIMEOUT = 8
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def _strip_tags(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def _http_get(url: str, timeout: int = 10) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        raw = resp.read()
        cset = resp.headers.get_content_charset() or "utf-8"
        return raw.decode(cset, errors="ignore")


def _fetch_page_text(url: str, max_chars: int = PAGE_MAX_CHARS) -> str:
    """抓取网页正文文本（保留表格内容），失败或非 HTML 时返回空字符串。"""
    try:
        page = _http_get(url, timeout=FETCH_TIMEOUT)
    except Exception:  # noqa: BLE001 - 抓取失败静默跳过，不影响搜索本身
        return ""
    if len(page) > 5_000_000 or "<html" not in page.lower() and "<body" not in page.lower():
        return ""
    # 去掉脚本/样式/注释
    page = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", page)
    page = re.sub(r"(?is)<!--.*?-->", " ", page)
    # 表格：单元格间加分隔符、行间换行，尽量保留表格语义
    page = re.sub(r"(?i)</t[dh]>", " | ", page)
    page = re.sub(r"(?i)</tr>", "\n", page)
    page = re.sub(r"(?i)<br\s*/?>", "\n", page)
    page = re.sub(r"(?i)</(p|div|li|h[1-6]|dt|dd)>", "\n", page)
    text = _strip_tags(page)
    text = re.sub(r"[ \t\u3000]+", " ", text)
    text = re.sub(r"( *\| *){2,}", " | ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    text = text.strip()
    return text[:max_chars]


def _search_duckduckgo(query: str, limit: int = FREE_MAX) -> list:
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
    page = _http_get(url)
    items = re.findall(
        r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>',
        page,
        flags=re.S,
    )
    snips = re.findall(
        r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>', page, flags=re.S
    )
    results = []
    for i, (href, title) in enumerate(items[:limit]):
        results.append(
            {
                "title": _strip_tags(title),
                "url": html.unescape(href),
                "snippet": _strip_tags(snips[i]) if i < len(snips) else "",
            }
        )
    return results


def _search_bing(query: str, limit: int = FREE_MAX) -> list:
    url = "https://www.bing.com/search?q=" + urllib.parse.quote(query)
    page = _http_get(url)
    blocks = re.findall(r'<li class="b_algo".*?</li>', page, flags=re.S)
    results = []
    for block in blocks[:limit]:
        m = re.search(r'<h2[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', block, flags=re.S)
        if not m:
            continue
        href, title = m.group(1), _strip_tags(m.group(2))
        s = re.search(r"<p[^>]*>(.*?)</p>", block, flags=re.S)
        snippet = _strip_tags(s.group(1)) if s else ""
        results.append({"title": title, "url": href, "snippet": snippet})
    return results


def _search_baidu(query: str, limit: int = FREE_MAX) -> list:
    url = "https://www.baidu.com/s?wd=" + urllib.parse.quote(query)
    page = _http_get(url)
    # 百度结果容器：class 含 result 和 c-container
    blocks = re.findall(
        r'<div[^>]*class="[^"]*(?:result[^"]*)?c-container[^"]*"[^>]*>.*?</div>',
        page,
        flags=re.S,
    )
    results = []
    for block in blocks[:limit]:
        m = re.search(r'<h3[^>]*>\s*<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', block, flags=re.S)
        if not m:
            continue
        href, title = m.group(1), _strip_tags(m.group(2))
        # 摘要优先找 mu 标签之外的文字，取第一个含文字的 span/div
        s = re.search(r'<span[^>]*>(.*?)</span>', block, flags=re.S)
        snippet = _strip_tags(s.group(1)) if s else ""
        results.append({"title": title, "url": html.unescape(href), "snippet": snippet})
    return results


def _format_items(items: list) -> str:
    """把搜索结果格式化为文本，并自动抓取网页正文（含表格），补充摘要缺失的细节。"""
    lines = ["（联网搜索：当前使用免费公开搜索源，来源可靠性请自行核验）"]
    for it in items:
        lines.append(
            f"标题：{it['title']}\n链接：{it['url']}\n摘要：{it['snippet']}"
        )
    # 自动抓取正文：优先抓学校官网域名，最多抓 PAGE_FETCH_LIMIT 条；
    # 若结果中没有官网链接，则兜底抓第一条，尽量让模型拿到可核实的正文细节。
    targets = [it for it in items if _is_preferred_url(it["url"])][:PAGE_FETCH_LIMIT]
    if not targets and items:
        targets = items[:1]
    body_lines = []
    for it in targets:
        body = _fetch_page_text(it["url"])
        if body:
            body_lines.append(f"【{it['title']} 网页正文摘录】\n{body}")
    if body_lines:
        lines.append("\n".join(body_lines))
    return "\n\n".join(lines)


def _is_preferred_url(url: str) -> bool:
    """判断链接是否值得抓正文：优先学校官网域名，其他结果也尽量抓前几条。"""
    return "hhvc.edu.cn" in url.lower()


def _free_web_search(query: str, limit: int = FREE_MAX, with_pages: bool = True) -> str:
    """多源免费搜索降级：DuckDuckGo -> Bing -> Baidu，任一成功即返回。"""
    errors = []
    for name, fn in (
        ("DuckDuckGo", _search_duckduckgo),
        ("Bing", _search_bing),
        ("Baidu", _search_baidu),
    ):
        try:
            items = fn(query, limit)
            if items:
                if with_pages:
                    return _format_items(items)
                lines = ["（联网搜索：当前使用免费公开搜索源，来源可靠性请自行核验）"]
                for it in items:
                    lines.append(
                        f"标题：{it['title']}\n链接：{it['url']}\n摘要：{it['snippet']}"
                    )
                return "\n\n".join(lines)
            errors.append(f"{name}: 无结果")
        except Exception as e:  # noqa: BLE001
            errors.append(f"{name}: {e}")
    return "联网搜索暂不可用。原因: " + " | ".join(errors)


def _platform_search_available() -> bool:
    """判断平台联网搜索是否可用。
    平台 SearchClient 依赖 Coze 工作负载身份凭据（COZE_WORKLOAD_IDENTITY_API_KEY），
    独立部署（Railway/Render 等）时没有该凭据，调用会长时间挂起或失败，
    因此必须直接降级到免费公开搜索源，保证秒级响应。
    """
    return bool(os.getenv("COZE_WORKLOAD_IDENTITY_API_KEY"))


def _web_search(query: str) -> str:
    """执行联网搜索，返回格式化的网页结果。"""
    # 独立部署：没有平台凭据时直接走免费公开搜索源，避免 SearchClient 挂起
    if not _platform_search_available():
        fallback = _free_web_search(query)
        if "暂不可用" not in fallback:
            return fallback
        return f"联网搜索暂不可用。{fallback}"
    ctx = request_context.get() or new_context(method="campus_web_search")
    try:
        response = SearchClient(ctx=ctx).web_search(
            query=query, count=WEB_COUNT, need_summary=True
        )
        if not response.web_items:
            fallback = _free_web_search(query)
            if "暂无" not in fallback and "暂不可用" not in fallback:
                return fallback
            return "未检索到相关校园信息。"
        lines = []
        summary = getattr(response, "summary", None)
        if summary:
            lines.append(f"【AI摘要】{summary}")
        for item in response.web_items:
            title = getattr(item, "title", "") or ""
            site = getattr(item, "site_name", "") or ""
            url = getattr(item, "url", "") or ""
            snippet = getattr(item, "snippet", "") or ""
            publish_time = getattr(item, "publish_time", "") or ""
            lines.append(
                f"标题：{title}\n"
                f"来源：{site}\n"
                f"链接：{url}\n"
                f"发布时间：{publish_time}\n"
                f"摘要：{snippet}"
            )
        return "\n\n".join(lines)
    except Exception as e:  # noqa: BLE001 - 工具需要兜底所有异常并转成文本
        fallback = _free_web_search(query)
        if "暂不可用" not in fallback:
            return fallback
        return f"联网搜索暂不可用。原因: {e}"


@tool
def campus_web_search(query: str) -> str:
    """联网搜索与呼和浩特职业技术大学（呼职大）相关的全网公开信息。
    搜索范围不局限于学校官网，可涵盖：
    - 官方信息：官网通知、公告、校历、政策文件、新闻动态；
    - 全网资讯：新闻媒体报道、社交平台/论坛讨论、校园生活攻略、就业与专升本等升学数据、政策解读。
    适用于知识库未覆盖、需要最新时效信息，或需要了解网络公开讨论/评价的问题。
    使用建议：涉及非官网信息时，可在关键词中加入「呼和浩特职业技术大学 / 呼职大」以提升命中率。
    """
    return _web_search(query)