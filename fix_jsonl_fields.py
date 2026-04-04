#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复 JSONL 文件中的 year 和 score 字段类型。
- year: 统一为字符串
- score: 统一为浮点数
直接遍历 dataset/ 目录下的所有 .jsonl 文件，就地修改。
"""

import json
from pathlib import Path

DATASET_DIR = Path(__file__).parent / "dataset"


def fix_jsonl_files():
    jsonl_files = list(DATASET_DIR.rglob("*.jsonl"))
    print(f"共找到 {len(jsonl_files)} 个 JSONL 文件")

    total_records = 0
    fixed_records = 0

    for fpath in jsonl_files:
        records = []
        with open(fpath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)

                # year -> str
                if "year" in rec:
                    rec["year"] = str(rec["year"])

                # score -> float
                if "score" in rec:
                    rec["score"] = float(rec["score"])

                records.append(rec)

        # 写回
        with open(fpath, "w", encoding="utf-8") as f:
            for rec in records:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

        total_records += len(records)
        fixed_records += len(records)

    print(f"修复完成，共处理 {fixed_records}/{total_records} 条记录")


if __name__ == "__main__":
    fix_jsonl_files()
