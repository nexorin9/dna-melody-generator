"""
DNA 序列解析模块
支持 FASTA 和 GenBank 格式的加载与解析
"""

from typing import List, Tuple, Optional
import os


def validate_sequence(sequence: str) -> bool:
    """
    验证 DNA 序列是否合法

    Args:
        sequence: 待验证的 DNA 序列字符串

    Returns:
        True 如果序列只包含合法字符 (A, T, C, G)，否则 False
    """
    valid_chars = set('ATCGatcg')
    return all(c in valid_chars for c in sequence)


def load_fasta(filepath: str) -> List[Tuple[str, str]]:
    """
    加载 FASTA 格式的 DNA 序列文件

    Args:
        filepath: FASTA 文件路径

    Returns:
        列表，每个元素为 (sequence_id, sequence) 元组
        sequence_id 是 FASTA 头部的标识符（去除 '>' 符号）
        sequence 是大写的 DNA 序列

    Raises:
        FileNotFoundError: 如果文件不存在
        ValueError: 如果文件格式错误
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"文件不存在: {filepath}")

    sequences = []
    current_id = None
    current_seq = []

    with open(filepath, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()

            # 跳过空行
            if not line:
                continue

            # 处理 FASTA 头部
            if line.startswith('>'):
                # 保存之前累积的序列
                if current_id is not None:
                    seq_str = ''.join(current_seq)
                    sequences.append((current_id, seq_str))

                # 解析新的头部
                current_id = line[1:].split()[0]  # 取第一个单词作为 ID
                current_seq = []

            else:
                # 序列行
                if current_id is None:
                    raise ValueError(f"第 {line_num} 行：序列数据出现在头部之前")

                # 验证序列字符
                if not validate_sequence(line):
                    invalid_chars = set(line.upper()) - set('ATCG')
                    raise ValueError(
                        f"第 {line_num} 行包含非法字符: {invalid_chars}"
                    )

                current_seq.append(line.upper())

        # 保存最后一个序列
        if current_id is not None:
            seq_str = ''.join(current_seq)
            sequences.append((current_id, seq_str))

    if not sequences:
        raise ValueError("文件中没有找到有效的序列")

    return sequences


def load_genbank(filepath: str) -> List[Tuple[str, str, List[dict]]]:
    """
    加载 GenBank 格式的 DNA 序列文件

    Args:
        filepath: GenBank 文件路径

    Returns:
        列表，每个元素为 (sequence_id, sequence, features) 元组
        sequence_id: 序列标识符
        sequence: 大写的 DNA 序列
        features: 特征列表，每个特征为字典
            - type: 特征类型（如 'CDS', 'gene', 'regulatory'）
            - location: 位置信息（字符串格式）
            - qualifiers: 限定符字典

    Raises:
        FileNotFoundError: 如果文件不存在
        ValueError: 如果文件格式错误
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"文件不存在: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 解析序列
    sequences = []

    # 查找 ORIGIN 开始标记
    origin_match = content.find('ORIGIN')
    if origin_match == -1:
        raise ValueError("未找到 'ORIGIN' 标记")

    # 提取序列部分
    seq_section = content[origin_match:]

    # 提取序列数据（忽略数字和空格）
    lines = seq_section.split('\n')
    sequence = []

    for line in lines[1:]:  # 跳过 ORIGIN 行
        line = line.strip()
        if not line:
            continue
        if line.startswith('//'):  # 序列结束
            break

        # 提取序列数据（跳过行首的数字）
        parts = line.split()
        if parts:
            # 第一部分是数字，后续是序列
            seq_part = ''.join(parts[1:])
            sequence.append(seq_part.upper())

    full_sequence = ''.join(sequence)

    # 提取特征表（如果存在）
    features = []
    if 'FEATURES' in content:
        features = _parse_features(content)

    # 提取序列 ID（从 LOCUS 行）
    seq_id = _extract_seq_id(content)

    sequences.append((seq_id, full_sequence, features))

    return sequences


def _extract_seq_id(content: str) -> str:
    """从 GenBank 内容中提取序列 ID"""
    for line in content.split('\n'):
        line = line.strip()
        if line.startswith('LOCUS'):
            # LOCUS 格式：LOCUS <name> <length> bp ...
            parts = line.split()
            if len(parts) > 1:
                return parts[1]
            return "unknown"
    return "unknown"


def _parse_features(content: str) -> List[dict]:
    """解析 GenBank 文件中的 FEATURES 表"""
    features = []

    features_start = content.find('FEATURES')
    if features_start == -1:
        return features

    # 定位到 FEATURES 表开始
    features_section = content[features_start:]

    # 查找 ORIGIN 标记
    origin_pos = features_section.find('ORIGIN')
    if origin_pos == -1:
        origin_pos = len(features_section)

    features_section = features_section[:origin_pos]
    lines = features_section.split('\n')

    current_feature = None

    for line in lines[1:]:  # 跳过 FEATURES 标题行
        line = line.rstrip()
        if not line or line.startswith('//'):
            if current_feature:
                features.append(current_feature)
            break

        # 检查是否是新特征的开始
        if line.startswith('     ') and not line.startswith('     /'):
            # 新特征行：格式为 "     feature_name location"
            stripped = line.strip()
            if ' ' in stripped:
                parts = stripped.split(' ', 1)
                feature_type = parts[0]
                location = parts[1] if len(parts) > 1 else ""

                # 保存之前的特征
                if current_feature:
                    features.append(current_feature)

                current_feature = {
                    'type': feature_type,
                    'location': location,
                    'qualifiers': {}
                }
        elif line.startswith('     /') and current_feature:
            # 特征限定符：格式为 "     /key=value" 或 "     /key=value"
            stripped = line.strip()
            if '=' in stripped:
                key, value = stripped.split('=', 1)
                key = key.lstrip('/')
                # 移除两边的引号
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                current_feature['qualifiers'][key] = value
        elif line.startswith('     ') and current_feature:
            # 续行（位置信息或限定符值的延续）
            stripped = line.strip()
            if current_feature['location'].endswith(','):
                # 位置信息续行
                current_feature['location'] += ' ' + stripped
            elif current_feature['qualifiers']:
                # 限定符值续行
                last_key = list(current_feature['qualifiers'].keys())[-1]
                current_feature['qualifiers'][last_key] += ' ' + stripped

    # 保存最后一个特征
    if current_feature:
        features.append(current_feature)

    return features


def split_codons(sequence: str) -> List[str]:
    """
    将 DNA 序列按密码子（3个碱基）分组

    Args:
        sequence: DNA 序列字符串

    Returns:
        密码子列表，每个元素为 3 个碱基的字符串
        如果序列长度不是 3 的倍数，最后一组会包含剩余碱基

    Examples:
        >>> split_codons("ATGCGATCG")
        ['ATG', 'CGA', 'TCG']

        >>> split_codons("ATGCGA")
        ['ATG', 'CGA']

        >>> split_codons("ATG")
        ['ATG']
    """
    if not sequence:
        return []

    codons = []
    for i in range(0, len(sequence), 3):
        codon = sequence[i:i+3]
        codons.append(codon)

    return codons


def get_gc_content(sequence: str) -> float:
    """
    计算序列的 GC 含量

    Args:
        sequence: DNA 序列字符串

    Returns:
        GC 含量（0.0-1.0），表示 GC 碱基占总碱基的比例
    """
    if not sequence:
        return 0.0

    sequence = sequence.upper()
    gc_count = sequence.count('G') + sequence.count('C')
    return gc_count / len(sequence)


def get_sequence_stats(sequence: str) -> dict:
    """
    计算序列的统计信息

    Args:
        sequence: DNA 序列字符串

    Returns:
        包含统计信息的字典：
        - length: 序列长度
        - gc_content: GC 含量
        - base_counts: 各碱基数量
        - codon_count: 密码子数量
    """
    if not sequence:
        return {
            'length': 0,
            'gc_content': 0.0,
            'base_counts': {'A': 0, 'T': 0, 'C': 0, 'G': 0},
            'codon_count': 0
        }

    sequence = sequence.upper()
    length = len(sequence)
    gc_content = get_gc_content(sequence)
    base_counts = {
        'A': sequence.count('A'),
        'T': sequence.count('T'),
        'C': sequence.count('C'),
        'G': sequence.count('G')
    }
    codon_count = (length + 2) // 3  # 向上取整

    return {
        'length': length,
        'gc_content': gc_content,
        'base_counts': base_counts,
        'codon_count': codon_count
    }


def read_sequence(filepath: str) -> List[Tuple[str, str]]:
    """
    通用序列读取函数，自动识别文件格式

    Args:
        filepath: 文件路径（支持 .fasta, .fa, .gb, .genbank）

    Returns:
        列表，每个元素为 (sequence_id, sequence) 元组
    """
    ext = os.path.splitext(filepath)[1].lower()

    if ext in ['.fasta', '.fa']:
        return load_fasta(filepath)
    elif ext in ['.gb', '.genbank']:
        gb_result = load_genbank(filepath)
        # 转换为统一格式
        return [(seq_id, seq) for seq_id, seq, _ in gb_result]
    else:
        # 尝试作为 FASTA 处理
        return load_fasta(filepath)


def get_cds_features(genbank_path: str) -> List[Tuple[str, str, int, int]]:
    """
    从 GenBank 文件中提取所有 CDS（编码区）特征

    Args:
        genbank_path: GenBank 文件路径

    Returns:
        CDS 特征列表，每个元素为 (feature_id, sequence, start, end) 元组
        start 和 end 是 0-based 位置
    """
    if not os.path.exists(genbank_path):
        raise FileNotFoundError(f"文件不存在: {genbank_path}")

    with open(genbank_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 解析序列
    origin_match = content.find('ORIGIN')
    if origin_match == -1:
        raise ValueError("未找到 'ORIGIN' 标记")

    seq_section = content[origin_match:]
    lines = seq_section.split('\n')
    sequence = []

    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue
        if line.startswith('//'):
            break
        parts = line.split()
        if parts:
            seq_part = ''.join(parts[1:])
            sequence.append(seq_part.upper())

    full_sequence = ''.join(sequence)

    # 解析 FEATURES 表
    features = []
    if 'FEATURES' in content:
        features = _parse_features(content)

    # 提取 CDS 特征
    cds_list = []
    for feature in features:
        if feature['type'] == 'CDS':
            location = feature.get('location', '')
            qualifiers = feature.get('qualifiers', {})

            # 获取 CDS 的序列
            cds_seq = _parse_location_to_sequence(location, full_sequence)

            # 获取 ID（来自 /gene 或 /product）
            cds_id = qualifiers.get('gene', qualifiers.get('product', 'unknown'))

            # 解析位置获取 start 和 end
            start, end = _parse_location_range(location, len(full_sequence))

            if cds_seq:
                cds_list.append((cds_id, cds_seq, start, end))

    return cds_list


def _parse_location_to_sequence(location: str, sequence: str) -> str:
    """
    从位置字符串解析出对应的序列

    Args:
        location: 位置字符串（如 '1..100', 'complement(150..200)')
        sequence: 完整序列

    Returns:
        对应的子序列
    """
    location = location.strip()

    # 处理 complement()
    is_complement = False
    if location.startswith('complement('):
        is_complement = True
        location = location[11:-1]

    # 处理 join()
    if location.startswith('join('):
        location = location[5:-1]
        parts = location.split(',')
        sequences = []
        for part in parts:
            sub_seq = _parse_single_location(part.strip(), sequence)
            if sub_seq:
                sequences.append(sub_seq)
        return ''.join(sequences)

    return _parse_single_location(location, sequence)


def _parse_single_location(location: str, sequence: str) -> str:
    """解析单个位置范围"""
    try:
        if '..' in location:
            start, end = location.split('..')
            start = int(start.strip()) - 1  # 转为 0-based
            end = int(end.strip())
            sub_seq = sequence[start:end]
            return sub_seq
        elif location.isdigit():
            pos = int(location) - 1
            return sequence[pos:pos+1]
    except (ValueError, IndexError):
        pass
    return ''


def _parse_location_range(location: str, seq_length: int) -> Tuple[int, int]:
    """
    解析位置范围，返回 (start, end) 元组（0-based）

    Args:
        location: 位置字符串
        seq_length: 序列长度

    Returns:
        (start, end) 元组
    """
    location = location.strip()

    # 处理 complement() 和 join()
    if location.startswith('complement('):
        location = location[11:-1]
    if location.startswith('join('):
        location = location[5:-1]
        # 对于 join，返回第一个位置的范围
        if ',' in location:
            location = location.split(',')[0].strip()

    try:
        if '..' in location:
            start, end = location.split('..')
            return (int(start) - 1, int(end))  # 0-based start
    except (ValueError, IndexError):
        pass

    return (0, seq_length)


def get_non_coding_regions(genbank_path: str) -> List[Tuple[str, str, int, int]]:
    """
    从 GenBank 文件中提取非编码区（排除所有 CDS）

    Args:
        genbank_path: GenBank 文件路径

    Returns:
        非编码区列表，每个元素为 (region_id, sequence, start, end)
    """
    if not os.path.exists(genbank_path):
        raise FileNotFoundError(f"文件不存在: {genbank_path}")

    with open(genbank_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 解析序列
    origin_match = content.find('ORIGIN')
    if origin_match == -1:
        raise ValueError("未找到 'ORIGIN' 标记")

    seq_section = content[origin_match:]
    lines = seq_section.split('\n')
    sequence = []

    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue
        if line.startswith('//'):
            break
        parts = line.split()
        if parts:
            seq_part = ''.join(parts[1:])
            sequence.append(seq_part.upper())

    full_sequence = ''.join(sequence)

    # 解析 CDS 特征
    features = []
    if 'FEATURES' in content:
        features = _parse_features(content)

    # 提取所有 CDS 的位置范围
    cds_ranges = []
    for feature in features:
        if feature['type'] == 'CDS':
            location = feature.get('location', '')
            start, end = _parse_location_range(location, len(full_sequence))
            if start < end:
                cds_ranges.append((start, end))

    # 合并重叠的 CDS 区域
    cds_ranges.sort()
    merged_ranges = []
    for start, end in cds_ranges:
        if merged_ranges and start <= merged_ranges[-1][1]:
            merged_ranges[-1] = (merged_ranges[-1][0], max(merged_ranges[-1][1], end))
        else:
            merged_ranges.append((start, end))

    # 提取非编码区
    non_coding = []
    prev_end = 0
    region_num = 1

    for start, end in merged_ranges:
        # 前一个非编码区
        if prev_end < start:
            seq = full_sequence[prev_end:start]
            non_coding.append((f"intergenic_{region_num}", seq, prev_end, start))
            region_num += 1
        prev_end = max(prev_end, end)

    # 最后的非编码区
    if prev_end < len(full_sequence):
        seq = full_sequence[prev_end:]
        non_coding.append((f"intergenic_{region_num}", seq, prev_end, len(full_sequence)))

    return non_coding

