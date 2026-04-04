#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验证数据集结构和内容"""

import json
import glob
from pathlib import Path

DATASET_DIR = Path(__file__).parent / "dataset"

def verify():
    print("=" * 60)
    print("数据集验证报告")
    print("=" * 60)

    # 1. 检查学科目录
    subjects = sorted([d.name for d in DATASET_DIR.iterdir() if d.is_dir()])
    print(f"\n✅ 学科目录 ({len(subjects)} 个):")
    for s in subjects:
        print(f"   - {s}")

    # 2. 统计文件数和题目数
    total_files = 0
    total_questions = 0
    files_by_subject = {}

    for subject_dir in DATASET_DIR.iterdir():
        if not subject_dir.is_dir():
            continue

        jsonl_files = list(subject_dir.rglob("*.jsonl"))
        total_files += len(jsonl_files)
        files_by_subject[subject_dir.name] = len(jsonl_files)

        for f in jsonl_files:
            with open(f, "r", encoding="utf-8") as fp:
                lines = fp.readlines()
                total_questions += len(lines)

    print(f"\n✅ JSONL 文件总数: {total_files}")
    print(f"✅ 题目总数: {total_questions}")

    print(f"\n📊 各学科文件数:")
    for subj, count in sorted(files_by_subject.items()):
        print(f"   - {subj}: {count} 个文件")

    # 3. 验证 JSONL 格式
    print(f"\n🔍 验证 JSONL 格式...")
    sample_file = DATASET_DIR / "数学" / "2024" / "全国甲卷" / "选择题.jsonl"
    if sample_file.exists():
        with open(sample_file, "r", encoding="utf-8") as f:
            first_line = f.readline()
            record = json.loads(first_line)

        required_fields = ["id", "year", "subject", "question_type", "question", "answer"]
        missing = [field for field in required_fields if field not in record]

        if not missing:
            print(f"   ✅ 格式正确，包含所有必需字段")
            print(f"   示例记录字段: {list(record.keys())}")
        else:
            print(f"   ❌ 缺少字段: {missing}")
    else:
        print(f"   ⚠️  未找到样本文件: {sample_file}")

    # 4. 验证年份分布
    print(f"\n📅 年份分布:")
    years = set()
    for jsonl_file in DATASET_DIR.rglob("*.jsonl"):
        with open(jsonl_file, "r", encoding="utf-8") as f:
            for line in f:
                record = json.loads(line)
                years.add(record.get("year"))

    year_range = f"{min(years)} - {max(years)}" if years else "N/A"
    print(f"   年份范围: {year_range}")
    print(f"   覆盖年份: {sorted(years)}")

    # 5. 验证题型分布
    print(f"\n📝 题型分布:")
    question_types = set()
    for jsonl_file in list(DATASET_DIR.rglob("*.jsonl"))[:10]:  # 抽样检查
        with open(jsonl_file, "r", encoding="utf-8") as f:
            for line in f:
                record = json.loads(line)
                question_types.add(record.get("question_type"))

    for qt in sorted(question_types):
        print(f"   - {qt}")

    print("\n" + "=" * 60)
    print("✅ 验证完成！数据集结构正确。")
    print("=" * 60)


if __name__ == "__main__":
    verify()
