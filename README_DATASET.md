# 高考数据集 (GAOKAO Dataset)

本数据集整合了中国高考（GAOKAO）历年考试题目数据，按学科、年份、考试类型进行结构化分类，便于 Hugging Face Datasets 自动识别和加载。

---

## 📊 数据集概览

| 指标 | 数值 |
|------|------|
| **题目总数** | 3,126 题 |
| **学科覆盖** | 9 个（语文、数学、英语、物理、化学、生物、地理、政治、历史） |
| **年份范围** | 2010 - 2024 年 |
| **数据来源** | [GAOKAO-Bench](https://github.com/OpenLMLab/GAOKAO-Bench)（2010-2022）、[GAOKAO-Bench-Updates](https://github.com/OpenLMLab/GAOKAO-Bench-Updates)（2023-2024） |
| **数据格式** | JSONL（每行一个 JSON 对象） |

### 学科题量统计

| 学科 | 题目数量 |
|------|----------|
| 数学 | 936 |
| 英语 | 376 |
| 历史 | 472 |
| 政治 | 433 |
| 生物 | 288 |
| 化学 | 148 |
| 物理 | 127 |
| 地理 | 69 |
| 语文 | 277 |

---

## 📁 目录结构

数据集按 **学科 → 年份 → 考试类型（卷别/省份）** 三级目录组织：

```
dataset/
├── 语文/
├── 数学/
│   ├── 2010/
│   │   └── 新课标卷/
│   │       ├── 选择题.jsonl
│   │       ├── 填空题.jsonl
│   │       └── 解答题.jsonl
│   ├── 2011/
│   ├── ...
│   └── 2024/
├── 英语/
├── 物理/
├── 化学/
├── 生物/
├── 地理/
├── 政治/
├── 历史/
└── 其他/          # 放古老学科或暂不归类的数据
```

### 设计原则

1. **学科归一化**：文科数学、理科数学统一归入「数学」学科
2. **年份分类**：每个年份一个子文件夹，方便按年份筛选
3. **考试类型细分**：
   - **高考**：精确到卷别（全国甲卷、全国乙卷、新高考卷、新课标卷、北京卷、上海卷等）
   - **模考**：精确到省份（待扩展）
   - **竞赛**：单独分类（待扩展）
4. **JSONL 格式**：Hugging Face Datasets 可直接识别加载，无需额外转换

---

## 🔧 数据字段

每条题目记录包含以下字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `id` | string | 题目唯一标识符 |
| `year` | int | 考试年份 |
| `subject` | string | 学科（语文/数学/英语/物理/化学/生物/地理/政治/历史） |
| `question_type` | string | 题型（选择题/填空题/解答题/阅读理解/完形填空等） |
| `exam_type` | string | 考试类型（`gaokao` 表示高考） |
| `paper_type` | string | 试卷类型/卷别（全国甲卷/全国乙卷/新高考卷/新课标卷等） |
| `province` | string/null | 省份（如有，如北京、上海等） |
| `question` | string | 题目内容（含 LaTeX 公式） |
| `answer` | string | 标准答案（选择题为 JSON 数组字符串，主观题为文本） |
| `analysis` | string | 解析/详解 |
| `score` | int | 题目分值 |
| `source` | string | 数据来源（`GAOKAO-Bench` 或 `GAOKAO-Bench-Updates`） |
| `source_file` | string | 原始源文件名 |

### 示例记录

```json
{
  "id": "GAOKAO-Bench-2024_2024_Math_MCQs_0",
  "year": 2024,
  "subject": "数学",
  "question_type": "选择题",
  "exam_type": "gaokao",
  "paper_type": "全国甲卷",
  "province": null,
  "question": "1. 若 $z=5+\\mathrm{i}$, 则 $\\mathrm{i}(\\bar{z}+z)=(\\quad)$\nA. 10 i\nB. 2 i\nC. 10\nD. 2",
  "answer": "[\"A\"]",
  "analysis": "【详解】由 $z=5+\\mathrm{i} \\Rightarrow \\bar{z}=5-\\mathrm{i}, z+\\bar{z}=10$, 则 $\\mathrm{i}(\\bar{z}+z)=10 \\mathrm{i}$.\n故选：A",
  "score": 5,
  "source": "GAOKAO-Bench-Updates",
  "source_file": "GAOKAO-Bench-2024/2024_Math_MCQs.json"
}
```

---

## 🚀 使用方法

### 本地加载

```python
from datasets import load_dataset

# 加载全部学科
ds = load_dataset("json", data_files="dataset/**/*.jsonl")

# 加载特定学科
ds = load_dataset("json", data_files="dataset/数学/**/*.jsonl")

# 加载特定年份和卷别
ds = load_dataset("json", data_files="dataset/数学/2024/全国甲卷/选择题.jsonl")
```

### 按条件筛选

```python
# 筛选 2024 年数学选择题
import glob
files = glob.glob("dataset/数学/2024/**/选择题.jsonl", recursive=True)
ds = load_dataset("json", data_files=files)

# 筛选所有全国卷数学题
files = glob.glob("dataset/数学/**/全国*/选择题.jsonl", recursive=True)
ds = load_dataset("json", data_files=files)
```

### 转换为 Parquet（可选）

如果需要列式存储格式，可使用以下脚本转换：

```python
import glob
from datasets import load_dataset

files = glob.glob("dataset/**/*.jsonl", recursive=True)
ds = load_dataset("json", data_files=files)

# 保存为 Parquet
ds["train"].to_parquet("gaokao_dataset.parquet")
```

---

## 🔄 数据转换

从原始源数据到本数据集的转换通过 `convert_data.py` 脚本完成：

```bash
# 1. 确保源仓库已克隆
git clone https://github.com/OpenLMLab/GAOKAO-Bench.git source_repos/GAOKAO-Bench
git clone https://github.com/OpenLMLab/GAOKAO-Bench-Updates.git source_repos/GAOKAO-Bench-Updates

# 2. 运行转换脚本
python convert_data.py
```

脚本会自动：
1. 读取两个源仓库的 JSON 数据
2. 按学科/年份/考试类型分类
3. 生成 JSONL 文件到 `dataset/` 目录
4. 生成目录树文件 `DATASET_TREE.md`
5. 输出统计数据

---

## 📂 数据来源

### GAOKAO-Bench

- **仓库地址**：https://github.com/OpenLMLab/GAOKAO-Bench
- **数据范围**：2010-2022 年
- **题目数量**：2,811 题（客观题 1,781 + 主观题 1,030）
- **许可证**：Apache-2.0

### GAOKAO-Bench-Updates

- **仓库地址**：https://github.com/OpenLMLab/GAOKAO-Bench-Updates
- **数据范围**：2023-2024 年
- **题目类型**：选择题为主
- **许可证**：Apache-2.0

---

## 📝 扩展指南

### 添加新数据

1. **添加新年份高考题**：
   - 将 JSON 文件放入对应学科文件夹
   - 运行 `convert_data.py` 自动分类

2. **添加模考数据**：
   - 模考数据应按 **省份** 分类（如 `北京市一模`、`上海市二模`）
   - 可在 `convert_data.py` 中添加模考文件名的识别规则

3. **添加竞赛数据**：
   - 建议在 `dataset/` 下创建 `其他/竞赛/` 目录
   - 竞赛类型可在 `exam_type` 字段中标识为 `competition`

4. **添加新学科**：
   - 如需添加如"基本能力"、"信息技术"等学科，在 `convert_data.py` 的 `SUBJECT_MAP` 中添加映射
   - 或在 `dataset/` 下直接创建新学科文件夹

### 目录结构约定

```
dataset/
├── {学科}/
│   └── {年份}/
│       └── {考试类型}/
│           ├── 选择题.jsonl
│           ├── 填空题.jsonl
│           └── 解答题.jsonl
└── 其他/                    # 暂未归类的数据
    └── 竞赛/               # 竞赛题（待扩展）
        └── {年份}/
            └── {竞赛名称}/
```

---

## ⚠️ 注意事项

1. **数据准确性**：本数据集仅做结构化整理，题目内容和答案的准确性由原始数据源保证
2. **格式兼容**：JSONL 格式宽松，Hugging Face Datasets、DuckDB、Pandas、Polars 等均可直接读取
3. **LaTeX 公式**：题目中的数学公式使用 LaTeX 格式存储，渲染需额外处理
4. **许可证**：原始数据采用 Apache-2.0 许可证，本数据集同样适用

---

## 📖 引用

如果本数据集对您的研究有帮助，请引用原始数据源：

```bibtex
@inproceedings{Zhang2023EvaluatingTP,
  title={Evaluating the Performance of Large Language Models on GAOKAO Benchmark},
  author={Xiaotian Zhang and Chunyang Li and Yi Zong and Zhengyu Ying and Liang He and Xipeng Qiu},
  year={2023}
}
```

---

## 📄 许可证

本数据集采用 Apache-2.0 许可证。详见 [LICENSE](LICENSE) 文件。
