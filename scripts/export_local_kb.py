"""从平台知识库导出已导入的呼职大官网资料，生成本地资料库 JSON。
输出: assets/data/campus_pages.json （独立部署模式下知识库兜底数据源）
"""
import json
import pathlib

from coze_coding_dev_sdk import Config, KnowledgeClient
from coze_coding_utils.runtime_ctx.context import new_context

QUERIES = [
    "热线电话", "学生证", "学籍", "校历", "宿舍", "成绩", "食堂",
    "学校简介", "招生", "就业", "图书馆", "资助", "教务", "通知公告",
    "新生复查", "开学", "报到", "奖学金", "社团活动", "校园卡",
]

MIN_TEXT = 30


def main() -> None:
    ctx = new_context(method="kb_export")
    client = KnowledgeClient(config=Config(), ctx=ctx)
    docs: dict[str, dict] = {}
    for q in QUERIES:
        try:
            resp = client.search(query=q, top_k=20, min_score=0.0)
        except Exception as e:  # noqa: BLE001
            print(f"[FAIL] search {q}: {e}")
            continue
        for c in resp.chunks:
            text = (c.content or "").strip()
            if len(text) < MIN_TEXT:
                continue
            key = c.doc_id or c.chunk_id or text[:60]
            if key not in docs:
                docs[key] = {"title": q, "url": getattr(c, "url", "") or "", "text": text}
    pages = list(docs.values())
    out_dir = pathlib.Path("assets/data")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "campus_pages.json"
    out_path.write_text(
        json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    total = sum(len(p["text"]) for p in pages)
    print(f"[OK] 导出 {len(pages)} 个片段, 共 {total} 字符 -> {out_path}")
    for p in pages[:6]:
        print("  -", p["title"], "|", p["text"][:40].replace("\n", " "))


if __name__ == "__main__":
    main()