#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""将综述正文中的 [@key] 占位符按首次出现顺序转换为顺序编码，
并依据 references.json 生成 GB/T 7714 风格、附 DOI 的参考文献表。
输出：综述_脑肿瘤分割骨干网络研究进展_终稿.md
"""
import json, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = sys.argv[1] if len(sys.argv) > 1 else "."
SRC = f"{BASE}/manuscript_source.md"
REFS = f"{BASE}/references.json"
OUT = f"{BASE}/manuscript.md"

text = open(SRC, encoding="utf-8").read()
text = text.replace("`[@key]`", "占位符")  # 避免说明行中的示例被误匹配
refs = json.load(open(REFS, encoding="utf-8"))

order = []
for m in re.finditer(r"\[@([a-z0-9_]+)\]", text):
    k = m.group(1)
    if k not in refs:
        print(f"FATAL: 引用了不存在的 key: {k}")
        sys.exit(1)
    if k not in order:
        order.append(k)

num = {k: i + 1 for i, k in enumerate(order)}

def repl(m):
    keys = m.group(1)
    ks = [k.strip() for k in keys.split(",") if k.strip()]
    return "[" + ",".join(str(num[k]) for k in ks) + "]"

# 支持 [@a][@b] 与 [@a,@b]
text2 = re.sub(r"\[@([a-z0-9_,\s]+)\]", repl, text)
text2 = text2.replace("][", ",")  # 相邻 [1][2] 合并为 [1,2]

def fmt_authors(auths, arxiv_order=False):
    names = []
    for a in auths[:3]:
        parts = a.split()
        if len(parts) >= 2:
            if arxiv_order:  # arXiv 为 "名 姓" 顺序
                family = parts[-1]
                initials = " ".join(p[0].upper() for p in parts[:-1] if p and p[0].isalpha())
            else:
                family = parts[0]
                initials = " ".join(p[0].upper() for p in parts[1:] if p and p[0].isalpha())
            names.append(f"{family} {initials}".strip())
        else:
            names.append(a)
    s = ", ".join(names)
    if len(auths) > 3:
        s += ", 等"
    return s

def fmt_ref(k, n):
    v = refs[k]
    is_arxiv = v.get("type") == "posted-content" or "arXiv" in (v.get("container") or "")
    au = fmt_authors(v.get("authors", []), arxiv_order=is_arxiv)
    title = v["title"].rstrip(".")
    year = v.get("year", "")
    doi = v["doi"]
    cont = (v.get("container") or "").strip()
    typ = v.get("type", "")
    vol, issue, pages = v.get("volume", ""), v.get("issue", ""), v.get("pages", "")
    vol_part = f", {vol}" + (f"({issue})" if issue else "") if vol else (f"({issue})" if issue else "")
    page_part = f": {pages}" if pages else ""
    if typ == "journal-article":
        return f"[{n}] {au}. {title}[J]. {cont}, {year}{vol_part}{page_part}. DOI: {doi}."
    if is_arxiv:
        aid = v.get("arxiv_id", doi.split("arXiv.")[-1])
        return f"[{n}] {au}. {title}[EB/OL]. ({year})[2026-12-12]. https://arxiv.org/abs/{aid}. DOI: {doi}."
    # 会议/书章
    return f"[{n}] {au}. {title}[C]//{cont}. {year}{page_part}. DOI: {doi}."

ref_lines = ["## 参考文献", ""]
for i, k in enumerate(order, 1):
    ref_lines.append(fmt_ref(k, i))
ref_text = "\n\n".join(ref_lines)

text2 = re.sub(r"## 参考文献.*", ref_text, text2, flags=re.S)
text2 = text2.replace("> **说明**：正文中 `[@key]` 为文献占位符，最终稿由脚本统一转换为顺序编码并与 `references.json` 中的已核实条目（均含 DOI）一一对应。图表位置已预留。",
                      "> **说明**：参考文献条目经 Crossref/arXiv 接口逐条核实（核实日期 2026-12-12），均附 DOI。定量数据取自各方法原文报告值，出处见表注。")

open(OUT, "w", encoding="utf-8").write(text2)
print(f"OK: {OUT}")
print(f"引用文献数: {len(order)} / 库中 {len(refs)}")
unused = [k for k in refs if k not in num]
print("未被引用的库条目:", unused)
