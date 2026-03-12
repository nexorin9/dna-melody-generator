# DNA Melody Generator

将 DNA 序列（ATCG）映射为音乐旋律，探索编码区与非编码区的音乐风格差异。

![DNA Melody](https://images.unsplash.com/photo-1530766804629-5296847c9755?w=800)

## 简介

DNA Melody Generator 是一个将生物遗传信息转化为音乐的艺术与科学项目。它使用先进的生物信息学技术，将 DNA 序列中的碱基（A、T、C、G）映射为音乐音符，生成独特的旋律。

主要特性：
- **多种映射算法**：1:1 映射、密码子映射、频率加权映射
- **旋律优化**：支持 neutral、focused、relaxed、excited 四种 mood 风格
- **编码区对比**：可对比基因编码区（exon）与非编码区（intron）的音乐差异
- **MIDI 输出**：生成标准 MIDI 文件，支持实时播放

## 技术栈

- **Biopython**：生物序列解析（FASTA、GenBank 格式）
- **Mido**：MIDI 文件生成与处理
- **Simpleaudio**：音频实时播放

## 安装

```bash
# 克隆项目
cd dna-melody-generator

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt
```

### 依赖说明

- **biopython >= 1.79**：用于解析 FASTA 和 GenBank 格式的 DNA 序列
- **mido >= 1.2.10**：用于生成和处理 MIDI 文件
- **simpleaudio >= 1.0**：用于实时播放生成的旋律（仅支持 Linux/Mac）

> 注意：Windows 用户如需播放功能，可能需要安装 [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/) 或使用 MIDI 文件导出功能。

## 快速开始

### 基本用法

```bash
# 直接输入 DNA 序列
python -m app.cli --sequence "ATGCGATCGATCGATCG"

# 从 FASTA 文件生成 MIDI
python -m app.cli --input data/test_sequences/hbb.fasta --output melody.mid

# 使用密码子映射算法
python -m app.cli --sequence "ATGCGATCG" --mapping codons --output result.mid

# 生成放松风格的旋律
python -m app.cli --sequence "ATGCGATCGATCG" --mood relaxed --output calm.mid
```

### CLI 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `--sequence` | 直接输入 DNA 序列 | `--sequence "ATGCGATCG"` |
| `--input` | 输入 FASTA/GenBank 文件 | `--input sequence.fasta` |
| `--mapping` | 选择映射算法 | `--mapping codons` (1to1/codons/frequency) |
| `--mood` | 选择旋律风格 | `--mood relaxed` (neutral/focused/relaxed/excited) |
| `--output` | 输出 MIDI 文件路径 | `--output melody.mid` |
| `--compare` | 对比编码区与非编码区 | `--compare --input sequence.gb` |

## 项目结构

```
dna-melody-generator/
├── src/                 # 核心代码库
│   ├── __init__.py
│   ├── dna.py          # DNA 序列解析模块
│   ├── mapping.py      # 音符映射算法
│   ├── melody.py       # 旋律生成与优化
│   └── midi.py         # MIDI 文件生成
├── app/                 # 应用层
│   ├── __init__.py
│   └── cli.py          # 命令行工具入口
├── data/                # 数据文件
│   ├── test_sequences/ # 测试序列
│   └── examples/       # 示例文件
├── tests/               # 单元测试
│   ├── __init__.py
│   ├── test_dna.py
│   ├── test_mapping.py
│   └── test_melody.py
├── README.md
├── requirements.txt
└── .gitignore
```

## 映射算法

### 1:1 映射（simple）
最直接的映射方式：
- A → C（中音）
- T → D（上中音）
- C → E（下加音）
- G → F（下中音）

### 密码子映射（codons）
将 64 种密码子分组映射到 7 音阶，考虑密码子的生物特性。

### 频率加权映射（frequency）
根据序列碱基频率自动选择合适的调式，使旋律更和谐。

## Mood 优化模式

| 模式 | 特点 | 适用场景 |
|------|------|----------|
| neutral | 保持原始音符顺序， минимальные 变化 | 科学分析 |
| focused | 增加中高频比例，节奏稳定 | 专注工作背景音乐 |
| relaxed | 减少音程跳跃（≤3 半音），平缓流畅 | 放松、冥想 |
| excited | 增加节奏变化和高音比例 | 活跃氛围 |

## 对比模式

使用 `--compare` 参数可同时生成编码区和非编码区的音乐：

```bash
python -m app.cli --input gene.gb --compare --output gene
# 生成：gene_exon.mid（编码区）和 gene_intron.mid（非编码区）
```

## 研究价值

本项目探索：
1. DNA 序列 Pattern 与音乐结构的关联性
2. 编码区（外显子）与非编码区（内含子）的音乐特征差异
3. 生物信息学与艺术创作的跨学科结合

## 许可证

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
