#!/usr/bin/env python3
"""
批量DOI解析验证脚本

验证一组DOI是否解析到正确的论文。
使用CrossRef API查询DOI对应的元数据，与预期的标题/作者进行比对。

用法：
  python verify_dois.py --input doi_list.txt
  python verify_dois.py --doi "10.1001/jama.2011.451" --expected-title "A predictive model for progression of CKD"

输入文件格式（每行一条）：
  DOI<TAB>预期标题（可选）

输出：
  - 控制台：逐条验证结果
  - 验证失败的DOI标记为❌，通过的标记为✅
"""

import json
import sys
import time
import urllib.request
import urllib.parse
import urllib.error
import argparse
from typing import Optional, Tuple


def query_crossref_by_doi(doi: str, timeout: int = 30) -> Optional[dict]:
    """通过DOI查询CrossRef API获取元数据"""
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}"
    req = urllib.request.Request(url, headers={
        # CrossRef Polite Pool: 替换为你自己的邮箱以获得更快的API响应
        "User-Agent": "SCI-Reference-Audit/1.0 (mailto:your-email@example.com)"
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("message", {})
    except urllib.error.HTTPError as e:
        print(f"  ❌ HTTP Error {e.code} for DOI: {doi}")
        return None
    except Exception as e:
        print(f"  ❌ Error querying CrossRef for DOI {doi}: {e}")
        return None


def extract_metadata(record: dict) -> dict:
    """从CrossRef记录中提取关键字段"""
    title = ""
    if record.get("title"):
        title = record["title"][0]

    authors = []
    for a in record.get("author", []):
        given = a.get("given", "")
        family = a.get("family", "")
        authors.append(f"{family} {given}".strip())

    journal = ""
    if record.get("container-title"):
        journal = record["container-title"][0]
    elif record.get("short-container-title"):
        journal = record["short-container-title"][0]

    volume = record.get("volume", "")
    issue = record.get("issue", "")
    page = record.get("page", "")

    year = ""
    pub_date = record.get("published", {}).get("date-parts", [[]])
    if pub_date and pub_date[0]:
        year = str(pub_date[0][0])

    doi = record.get("DOI", "")

    return {
        "title": title,
        "authors": "; ".join(authors[:6]) + (" et al." if len(authors) > 6 else ""),
        "journal": journal,
        "year": year,
        "volume": volume,
        "issue": issue,
        "page": page,
        "doi": doi,
    }


def verify_doi(doi: str, expected_title: Optional[str] = None) -> Tuple[bool, dict]:
    """验证单个DOI，返回(是否通过, 元数据)"""
    record = query_crossref_by_doi(doi)
    if not record:
        return False, {"doi": doi, "error": "CrossRef query failed"}

    meta = extract_metadata(record)

    if expected_title:
        # 简单的标题比对：忽略大小写和标点
        import re
        def normalize(s):
            return re.sub(r'[^a-z0-9]', '', s.lower())

        norm_actual = normalize(meta["title"])
        norm_expected = normalize(expected_title)

        if norm_actual == norm_expected:
            meta["title_match"] = "✅ exact"
        elif norm_expected in norm_actual and len(norm_expected) >= len(norm_actual) * 0.6:
            # 子串匹配需长度校验：预期标题长度≥实际标题60%，防止短标题误匹配
            meta["title_match"] = "⚠️ partial match"
        elif norm_actual in norm_expected and len(norm_actual) >= len(norm_expected) * 0.6:
            meta["title_match"] = "⚠️ partial match"
        else:
            meta["title_match"] = "❌ mismatch"

        return (norm_actual == norm_expected
                or (norm_expected in norm_actual and len(norm_expected) >= len(norm_actual) * 0.6)
                or (norm_actual in norm_expected and len(norm_actual) >= len(norm_expected) * 0.6)), meta
    else:
        # 无预期标题，仅检查DOI是否可解析
        meta["title_match"] = "— (no expected title)"
        return bool(meta["title"]), meta


def main():
    parser = argparse.ArgumentParser(description="批量DOI解析验证")
    parser.add_argument("--doi", help="单个DOI验证")
    parser.add_argument("--expected-title", help="预期标题（用于比对）")
    parser.add_argument("--input", help="输入文件路径（每行：DOI[TAB]预期标题）")
    parser.add_argument("--delay", type=float, default=1.0, help="请求间隔秒数（默认1.0）")
    args = parser.parse_args()

    dois_to_verify = []

    if args.doi:
        dois_to_verify.append((args.doi, args.expected_title))
    elif args.input:
        with open(args.input, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split("\t", 1)
                doi = parts[0].strip()
                title = parts[1].strip() if len(parts) > 1 else None
                dois_to_verify.append((doi, title))
    else:
        parser.print_help()
        sys.exit(1)

    print(f"🔬 DOI验证开始（共{len(dois_to_verify)}条）\n")

    passed = 0
    failed = 0

    for i, (doi, expected_title) in enumerate(dois_to_verify):
        print(f"[{i+1}/{len(dois_to_verify)}] DOI: {doi}")
        ok, meta = verify_doi(doi, expected_title)

        if ok:
            passed += 1
            print(f"  ✅ 验证通过")
        else:
            failed += 1
            print(f"  ❌ 验证失败")

        if "title" in meta:
            print(f"  标题: {meta['title']}")
        if "authors" in meta:
            print(f"  作者: {meta['authors']}")
        if "journal" in meta:
            print(f"  期刊: {meta['journal']}")
        if "year" in meta:
            print(f"  年份: {meta['year']}")
        if "volume" in meta and meta["volume"]:
            vol_str = meta["volume"]
            if meta.get("issue"):
                vol_str += f"({meta['issue']})"
            if meta.get("page"):
                vol_str += f":{meta['page']}"
            print(f"  卷期页: {vol_str}")
        if "title_match" in meta:
            print(f"  标题匹配: {meta['title_match']}")
        print()

        if i < len(dois_to_verify) - 1:
            time.sleep(args.delay)

    print(f"{'='*50}")
    print(f"验证完成：✅ {passed} 通过 / ❌ {failed} 失败 / 共 {len(dois_to_verify)} 条")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
