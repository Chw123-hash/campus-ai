"""知识库导入脚本（可复用）。

功能：抓取呼和浩特职业技术大学官网校园事务相关网页 → 提取纯文本 → 导入知识库
      （数据集 campus_affairs_knowledge），供「校园事务 AI 问答助手」RAG 检索使用。

用法：
    uv run python scripts/import_kb.py

如需扩充知识库，只需往 CAMPUS_URLS 中追加学校官网的校园事务页面链接即可。
"""

import urllib.request
from html.parser import HTMLParser

from coze_coding_dev_sdk import KnowledgeClient, Config, KnowledgeDocument, DataSourceType, ChunkConfig
from coze_coding_utils.runtime_ctx.context import new_context

KNOWLEDGE_TABLE = "campus_affairs_knowledge"

# 校园事务相关官网页面（可按需增删）
CAMPUS_URLS = [
    # 各职能部门服务师生热线电话（极具问答价值）
    "https://www.hhpu.edu.cn/info/1032/12361.htm",
    # 学校简介（官方概况）
    "https://www.hhpu.edu.cn/info/1003/13958.htm",
    # 学籍管理制度（呼职大发〔2026〕7号）
    "https://www.hhpu.edu.cn/csz/info/1005/2116.htm",
    # 新生入学资格复查通知
    "https://www.hhpu.edu.cn/csz/info/1009/3016.htm",
    # 学校通知公告栏目（最新一页）
    "https://www.hhpu.edu.cn/tzgg1.htm",
    # 教务处首页：通知公告 / 政策文件 / 学校校历
    "https://www.hhpu.edu.cn/csz/index.htm",
    # 学生工作部(人民武装部)首页：宿舍、奖助学金、规章制度
    "https://www.hhpu.edu.cn/csz1/index.htm",
    # 学校校历列表页
    "https://www.hhpu.edu.cn/jwc/lm5/xxxl.htm",
    # 2026~2027 学年第一学期校历详情
    "https://www.hhpu.edu.cn/csz/info/1033/2957.htm",
]

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)

# 块级标签：遇到这些标签视为换行分隔
_BLOCK_TAGS = {
    "p", "div", "li", "tr", "br", "h1", "h2", "h3", "h4", "h5",
    "td", "th", "section", "article", "ul", "ol", "table", "title",
}
_IGNORE_TAGS = {"script", "style", "noscript", "iframe", "svg", "head"}


class TextExtractor(HTMLParser):
    """提取 HTML 中的可见文本，块级标签之间保留换行。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self._skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in _IGNORE_TAGS:
            self._skip_depth += 1
        elif tag in _BLOCK_TAGS:
            self._newline()

    def handle_endtag(self, tag):
        if tag in _IGNORE_TAGS:
            self._skip_depth = max(0, self._skip_depth - 1)
        elif tag in _BLOCK_TAGS:
            self._newline()

    def handle_data(self, data):
        if self._skip_depth > 0:
            return
        text = data.strip()
        if text:
            self.parts.append(text)

    def _newline(self):
        if self.parts and not self.parts[-1].endswith("\n"):
            self.parts.append("\n")

    def get_text(self) -> str:
        raw = "".join(self.parts)
        lines = [ln.strip() for ln in raw.split("\n")]
        lines = [ln for ln in lines if ln]
        return "\n".join(lines)


def fetch_text(url: str) -> str:
    """抓取 URL 并提取可见文本。"""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = resp.read()
    charset = resp.headers.get_content_charset() or "utf-8"
    html = data.decode(charset, errors="ignore")
    parser = TextExtractor()
    parser.feed(html)
    return parser.get_text()


def main():
    ctx = new_context(method="kb_import")
    client = KnowledgeClient(config=Config(), ctx=ctx)

    documents = []
    for url in CAMPUS_URLS:
        try:
            text = fetch_text(url)
        except Exception as e:  # noqa: BLE001
            print(f"⚠️  抓取失败 {url}: {e}")
            continue
        if len(text) < 50:
            print(f"⚠️  内容过短跳过 {url}: len={len(text)}（可能页面为图片/PDF形式）")
            continue
        print(f"✅ 抓取成功 {url} -> {len(text)} 字符")
        documents.append(
            KnowledgeDocument(
                source=DataSourceType.TEXT,
                raw_data=f"来源URL: {url}\n\n{text}",
            )
        )

    if not documents:
        print("❌ 没有可导入的文档")
        return

    print(f"\n开始导入 {len(documents)} 个文本文档到 {KNOWLEDGE_TABLE} ...")
    chunk_config = ChunkConfig(
        separator="\n",
        max_tokens=2000,
        remove_extra_spaces=True,
    )
    response = client.add_documents(
        documents=documents,
        table_name=KNOWLEDGE_TABLE,
        chunk_config=chunk_config,
    )
    if response.code == 0:
        print(f"✅ 导入成功！共 {len(response.doc_ids)} 个文档")
        print(f"   IDs: {response.doc_ids}")
    else:
        print(f"❌ 导入失败: {response.msg}")


if __name__ == "__main__":
    main()