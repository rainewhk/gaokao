#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GAOKAO 数据集转换脚本
将 GAOKAO-Bench 和 GAOKAO-Bench-Updates 的原始数据转换为按学科/年份/考试类型分类的结构。
"""

import json
import os
import re
import shutil
from pathlib import Path
from collections import defaultdict

# ==================== 配置 ====================

# 源数据路径
SCRIPT_DIR = Path(__file__).parent
SOURCE_REPOS = SCRIPT_DIR / "source_repos"
BENCH_DIR = SOURCE_REPOS / "GAOKAO-Bench"
UPDATES_DIR = SOURCE_REPOS / "GAOKAO-Bench-Updates"

# 输出目录
OUTPUT_DIR = SCRIPT_DIR / "dataset"

# 学科映射
SUBJECT_MAP = {
    "Math": "数学",
    "Math_I": "数学",  # 理科数学
    "Math_II": "数学",  # 文科数学
    "English": "英语",
    "Chinese": "语文",
    "Physics": "物理",
    "Chemistry": "化学",
    "Biology": "生物",
    "Geography": "地理",
    "Political_Science": "政治",
    "History": "历史",
}

# 题型映射
QUESTION_TYPE_MAP = {
    "MCQs": "选择题",
    "Open-ended_Questions": "解答题",
    "Fill-in-the-Blank": "填空题",
    "Fill_in_Blanks": "填空题",
    "Cloze_Test": "完形填空",
    "Cloze_Passage": "完形填空",
    "Reading_Comp": "阅读理解",
    "Lang_and_Usage": "语言文字运用",
    "Modern_Lit": "现代文阅读",
    "Classical_Chinese_Reading": "文言文阅读",
    "Ancient_Poetry_Reading": "古代诗歌阅读",
    "Literary_Text_Reading": "文学类文本阅读",
    "Practical_Text_Reading": "实用类文本阅读",
    "Language_and_Writing_Skills_Open-ended_Questions": "语言文字运用（主观）",
    "Famous_Passages_and_Sentences_Dictation": "名篇名句默写",
    "Error_Correction": "短文改错",
    "Language_Cloze_Passage": "语法填空",
}


def extract_year_from_filename(filename: str) -> str:
    """从文件名提取年份范围"""
    match = re.search(r'(\d{4})(?:-(\d{4}))?', filename)
    if match:
        start = match.group(1)
        end = match.group(2)
        if end:
            return f"{start}-{end}"
        return start
    return "unknown"


def extract_subject_from_filename(filename: str) -> str:
    """从文件名提取学科标识"""
    for key in SUBJECT_MAP:
        if key in filename:
            return key
    return None


def extract_question_type_from_filename(filename: str) -> str:
    """从文件名提取题型标识"""
    for key in QUESTION_TYPE_MAP:
        if key in filename:
            return key
    return "other"


def parse_category(category_str: str, year: str) -> dict:
    """解析 category 字段，提取考试类型和卷别/省份信息"""
    category_str = category_str.strip()

    result = {
        "exam_type": "gaokao",  # 默认为高考
        "paper_type": "unknown",
        "province": None,
    }

    # 如果 category 太长（包含题目内容），说明格式不对，使用默认值
    if len(category_str) > 100:
        result["paper_type"] = "unknown"
        return result

    # 全国卷
    if "全国甲" in category_str or "甲卷" in category_str:
        result["paper_type"] = "全国甲卷"
    elif "全国乙" in category_str or "乙卷" in category_str:
        result["paper_type"] = "全国乙卷"
    elif "全国新高考" in category_str or "新高考" in category_str:
        result["paper_type"] = "新高考卷"
    elif "新课标" in category_str:
        # 根据年份判断
        year_int = int(year) if year.isdigit() else 2015
        if year_int <= 2012:
            result["paper_type"] = "新课标卷"
        else:
            result["paper_type"] = "全国卷"
    elif "北京" in category_str:
        result["paper_type"] = "北京卷"
        result["province"] = "北京"
    elif "上海" in category_str:
        result["paper_type"] = "上海卷"
        result["province"] = "上海"
    elif "天津" in category_str:
        result["paper_type"] = "天津卷"
        result["province"] = "天津"
    elif "浙江" in category_str:
        result["paper_type"] = "浙江卷"
        result["province"] = "浙江"
    elif "江苏" in category_str:
        result["paper_type"] = "江苏卷"
        result["province"] = "江苏"
    elif "山东" in category_str:
        result["paper_type"] = "山东卷"
        result["province"] = "山东"
    elif "广东" in category_str:
        result["paper_type"] = "广东卷"
        result["province"] = "广东"
    elif "四川" in category_str:
        result["paper_type"] = "四川卷"
        result["province"] = "四川"
    elif "重庆" in category_str:
        result["paper_type"] = "重庆卷"
        result["province"] = "重庆"
    elif "湖南" in category_str:
        result["paper_type"] = "湖南卷"
        result["province"] = "湖南"
    elif "湖北" in category_str:
        result["paper_type"] = "湖北卷"
        result["province"] = "湖北"
    elif "福建" in category_str:
        result["paper_type"] = "福建卷"
        result["province"] = "福建"
    elif "安徽" in category_str:
        result["paper_type"] = "安徽卷"
        result["province"] = "安徽"
    elif "江西" in category_str:
        result["paper_type"] = "江西卷"
        result["province"] = "江西"
    elif "辽宁" in category_str:
        result["paper_type"] = "辽宁卷"
        result["province"] = "辽宁"
    elif "陕西" in category_str:
        result["paper_type"] = "陕西卷"
        result["province"] = "陕西"
    elif "河南" in category_str:
        result["paper_type"] = "河南卷"
        result["province"] = "河南"
    elif "河北" in category_str:
        result["paper_type"] = "河北卷"
        result["province"] = "河北"
    elif "山西" in category_str:
        result["paper_type"] = "山西卷"
        result["province"] = "山西"
    elif "甘肃" in category_str:
        result["paper_type"] = "甘肃卷"
        result["province"] = "甘肃"
    elif "贵州" in category_str:
        result["paper_type"] = "贵州卷"
        result["province"] = "贵州"
    elif "云南" in category_str:
        result["paper_type"] = "云南卷"
        result["province"] = "云南"
    elif "广西" in category_str:
        result["paper_type"] = "广西卷"
        result["province"] = "广西"
    elif "西藏" in category_str:
        result["paper_type"] = "西藏卷"
        result["province"] = "西藏"
    elif "新疆" in category_str:
        result["paper_type"] = "新疆卷"
        result["province"] = "新疆"
    elif "宁夏" in category_str:
        result["paper_type"] = "宁夏卷"
        result["province"] = "宁夏"
    elif "海南" in category_str:
        result["paper_type"] = "海南卷"
        result["province"] = "海南"
    elif "内蒙古" in category_str:
        result["paper_type"] = "内蒙古卷"
        result["province"] = "内蒙古"
    elif "青海" in category_str:
        result["paper_type"] = "青海卷"
        result["province"] = "青海"
    elif "黑龙江" in category_str:
        result["paper_type"] = "黑龙江卷"
        result["province"] = "黑龙江"
    elif "吉林" in category_str:
        result["paper_type"] = "吉林卷"
        result["province"] = "吉林"
    else:
        result["paper_type"] = category_str if category_str else "unknown"

    return result


def process_json_file(file_path: Path) -> list:
    """处理单个 JSON 文件，返回题目列表"""
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    questions = data.get("example", [])
    return questions


def get_years_from_range(year_str: str) -> list:
    """从年份范围字符串展开为列表"""
    if "-" in year_str:
        parts = year_str.split("-")
        try:
            start = int(parts[0])
            end = int(parts[1])
            return [str(y) for y in range(start, end + 1)]
        except ValueError:
            return [year_str]
    return [year_str]


def collect_all_data():
    """收集所有源数据"""
    all_questions = []

    # 1. 处理 GAOKAO-Bench 客观题
    obj_dir = BENCH_DIR / "Data" / "Objective_Questions"
    if obj_dir.exists():
        for json_file in obj_dir.glob("*.json"):
            year_range = extract_year_from_filename(json_file.name)
            subject_key = extract_subject_from_filename(json_file.name)
            question_type = extract_question_type_from_filename(json_file.name)

            if not subject_key:
                print(f"[警告] 无法识别学科: {json_file.name}")
                continue

            subject = SUBJECT_MAP[subject_key]
            questions = process_json_file(json_file)

            for q in questions:
                year = str(q.get("year", ""))
                category = q.get("category", "")
                parsed_cat = parse_category(category, year)

                all_questions.append({
                    "id": f"{json_file.stem}_{q.get('index', 0)}",
                    "year": year,
                    "year_range": year_range,
                    "subject": subject,
                    "question_type": QUESTION_TYPE_MAP.get(question_type, question_type),
                    "exam_type": parsed_cat["exam_type"],
                    "paper_type": parsed_cat["paper_type"],
                    "province": parsed_cat["province"],
                    "category_original": category,
                    "question": q.get("question", ""),
                    "answer": q.get("answer", ""),
                    "analysis": q.get("analysis", ""),
                    "score": q.get("score", 0),
                    "source": "GAOKAO-Bench",
                    "source_file": json_file.name,
                })

    # 2. 处理 GAOKAO-Bench 主观题
    subj_dir = BENCH_DIR / "Data" / "Subjective_Questions"
    if subj_dir.exists():
        for json_file in subj_dir.glob("*.json"):
            year_range = extract_year_from_filename(json_file.name)
            subject_key = extract_subject_from_filename(json_file.name)
            question_type = extract_question_type_from_filename(json_file.name)

            if not subject_key:
                print(f"[警告] 无法识别学科: {json_file.name}")
                continue

            subject = SUBJECT_MAP[subject_key]
            questions = process_json_file(json_file)

            for q in questions:
                year = str(q.get("year", ""))
                category = q.get("category", "")
                parsed_cat = parse_category(category, year)

                all_questions.append({
                    "id": f"{json_file.stem}_{q.get('index', 0)}",
                    "year": year,
                    "year_range": year_range,
                    "subject": subject,
                    "question_type": QUESTION_TYPE_MAP.get(question_type, question_type),
                    "exam_type": parsed_cat["exam_type"],
                    "paper_type": parsed_cat["paper_type"],
                    "province": parsed_cat["province"],
                    "category_original": category,
                    "question": q.get("question", ""),
                    "answer": q.get("answer", ""),
                    "analysis": q.get("analysis", ""),
                    "score": q.get("score", 0),
                    "source": "GAOKAO-Bench",
                    "source_file": json_file.name,
                })

    # 3. 处理 GAOKAO-Bench-Updates
    updates_data_dir = UPDATES_DIR / "Data"
    if updates_data_dir.exists():
        for year_folder in updates_data_dir.glob("GAOKAO-Bench-*"):
            if not year_folder.is_dir():
                continue

            folder_year = year_folder.name.replace("GAOKAO-Bench-", "")

            for json_file in year_folder.glob("*.json"):
                year_range = extract_year_from_filename(json_file.name)
                subject_key = extract_subject_from_filename(json_file.name)
                question_type = extract_question_type_from_filename(json_file.name)

                if not subject_key:
                    print(f"[警告] 无法识别学科: {json_file.name}")
                    continue

                subject = SUBJECT_MAP[subject_key]
                questions = process_json_file(json_file)

                for q in questions:
                    year = str(q.get("year", folder_year))
                    category = q.get("category", "")
                    parsed_cat = parse_category(category, year)

                    all_questions.append({
                        "id": f"{year_folder.name}_{json_file.stem}_{q.get('index', 0)}",
                        "year": year,
                        "year_range": year_range,
                        "subject": subject,
                        "question_type": QUESTION_TYPE_MAP.get(question_type, question_type),
                        "exam_type": parsed_cat["exam_type"],
                        "paper_type": parsed_cat["paper_type"],
                        "province": parsed_cat["province"],
                        "category_original": category,
                        "question": q.get("question", ""),
                        "answer": q.get("answer", ""),
                        "analysis": q.get("analysis", ""),
                        "score": q.get("score", 0),
                        "source": "GAOKAO-Bench-Updates",
                        "source_file": str(json_file.relative_to(updates_data_dir)),
                    })

    return all_questions


def create_directory_structure(all_questions: list):
    """创建按学科/年份/考试类型分类的目录结构并写入数据"""

    # 清空并创建输出目录
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    OUTPUT_DIR.mkdir(parents=True)

    # 按学科/年份/试卷类型分组
    grouped = defaultdict(list)

    for q in all_questions:
        subject = q["subject"]
        year = q["year"]
        paper_type = q["paper_type"] or "unknown"
        key = (subject, year, paper_type)
        grouped[key].append(q)

    # 统计信息
    stats = defaultdict(lambda: defaultdict(int))

    # 写入文件
    for (subject, year, paper_type), questions in sorted(grouped.items()):
        # 学科目录
        subject_dir = OUTPUT_DIR / subject
        subject_dir.mkdir(exist_ok=True)

        # 年份子目录
        year_dir = subject_dir / year
        year_dir.mkdir(exist_ok=True)

        # 试卷类型子目录
        exam_dir = year_dir / paper_type
        exam_dir.mkdir(exist_ok=True)

        # 按题型分组写入
        by_type = defaultdict(list)
        for q in questions:
            by_type[q["question_type"]].append(q)

        for qtype, qlist in by_type.items():
            # 文件名：题型.jsonl
            safe_qtype = re.sub(r'[<>:"/\\|?*]', '_', qtype)
            output_file = exam_dir / f"{safe_qtype}.jsonl"

            with open(output_file, "w", encoding="utf-8") as f:
                for q in qlist:
                    # 转换为 Hugging Face Datasets 友好的格式
                    record = {
                        "id": q["id"],
                        "year": int(q["year"]) if q["year"].isdigit() else q["year"],
                        "subject": q["subject"],
                        "question_type": q["question_type"],
                        "exam_type": q["exam_type"],
                        "paper_type": q["paper_type"],
                        "province": q["province"],
                        "question": q["question"],
                        "answer": json.dumps(q["answer"], ensure_ascii=False) if isinstance(q["answer"], list) else q["answer"],
                        "analysis": q["analysis"],
                        "score": q["score"],
                        "source": q["source"],
                        "source_file": q["source_file"],
                    }
                    f.write(json.dumps(record, ensure_ascii=False) + "\n")

            stats[subject][qtype] += len(qlist)

    # 打印统计信息
    print("\n========== 数据统计 ==========")
    total = 0
    for subject in sorted(stats.keys()):
        print(f"\n【{subject}】")
        subject_total = 0
        for qtype, count in sorted(stats[subject].items()):
            print(f"  {qtype}: {count} 题")
            subject_total += count
        print(f"  小计: {subject_total} 题")
        total += subject_total

    print(f"\n总计: {total} 题")

    # 生成目录树文件
    generate_tree_file()

    return stats


def generate_tree_file():
    """生成目录树文本文件"""
    tree_lines = []

    def walk_dir(directory: Path, prefix: str = ""):
        entries = sorted([e for e in directory.iterdir() if e.is_dir()])
        files = sorted([e for e in directory.iterdir() if e.is_file()])

        all_items = entries + files
        for i, item in enumerate(all_items):
            is_last = (i == len(all_items) - 1)
            connector = "└── " if is_last else "├── "
            tree_lines.append(f"{prefix}{connector}{item.name}")

            if item.is_dir():
                extension = "    " if is_last else "│   "
                walk_dir(item, prefix + extension)

    tree_lines.append(OUTPUT_DIR.name)
    walk_dir(OUTPUT_DIR)

    tree_file = SCRIPT_DIR / "DATASET_TREE.md"
    with open(tree_file, "w", encoding="utf-8") as f:
        f.write("# 数据集目录树\n\n```\n")
        f.write("\n".join(tree_lines))
        f.write("\n```\n")

    print(f"\n目录树已保存到: {tree_file}")


def main():
    print("=" * 60)
    print("GAOKAO 数据集转换脚本")
    print("=" * 60)

    # 检查源目录
    if not BENCH_DIR.exists():
        print(f"[错误] 未找到 GAOKAO-Bench 目录: {BENCH_DIR}")
        print("请先运行: git clone https://github.com/OpenLMLab/GAOKAO-Bench.git source_repos/GAOKAO-Bench")
        return

    if not UPDATES_DIR.exists():
        print(f"[警告] 未找到 GAOKAO-Bench-Updates 目录: {UPDATES_DIR}")
        print("可选运行: git clone https://github.com/OpenLMLab/GAOKAO-Bench-Updates.git source_repos/GAOKAO-Bench-Updates")

    # 收集数据
    print("\n[1/2] 收集数据...")
    all_questions = collect_all_data()
    print(f"共收集 {len(all_questions)} 道题目")

    # 创建目录结构
    print("\n[2/2] 创建目录结构并写入数据...")
    stats = create_directory_structure(all_questions)

    print("\n========== 完成 ==========")
    print(f"输出目录: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
