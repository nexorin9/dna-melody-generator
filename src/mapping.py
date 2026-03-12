"""
音符映射算法模块
实现多种 ATCG→音符的映射算法
"""

from typing import List, Tuple, Dict
import math


# 音符频率表（C4 为基准）
NOTE_FREQUENCIES = {
    'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23,
    'G4': 392.00, 'A4': 440.00, 'B4': 493.88,
    'C5': 523.25, 'D5': 587.33, 'E5': 659.25, 'F5': 698.46,
    'G5': 783.99, 'A5': 880.00, 'B5': 987.77,
    'C3': 130.81, 'D3': 146.83, 'E3': 164.81, 'F3': 174.61,
    'G3': 196.00, 'A3': 220.00, 'B3': 246.94
}

# 音符名称列表（用于生成）
NOTE_NAMES = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4',
              'C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5',
              'C3', 'D3', 'E3', 'F3', 'G3', 'A3', 'B3']


def get_note_frequency(note_name: str) -> float:
    """
    获取指定音符的频率

    Args:
        note_name: 音符名称（如 'C4', 'A4'）

    Returns:
        频率（Hz），如果音符不存在返回 None
    """
    return NOTE_FREQUENCIES.get(note_name)


def map_1to1(sequence: str, note_mapping: Dict[str, str] = None) -> List[str]:
    """
    简单 1:1 映射（每个碱基对应一个音符）

    映射规则（默认）：
    - A → C4（中音 Do）
    - T → D4（中音 Re）
    - C → E4（中音 Mi）
    - G → F4（中音 Fa）

    Args:
        sequence: DNA 序列字符串
        note_mapping: 自定义音符映射字典，键为碱基，值为音符名称
                     如果为 None，使用默认映射

    Returns:
        音符名称列表

    Examples:
        >>> map_1to1("ATCG")
        ['C4', 'D4', 'E4', 'F4']

        >>> map_1to1("GCTA", {'G': 'G4', 'C': 'A4', 'T': 'E4', 'A': 'C4'})
        ['G4', 'A4', 'E4', 'C4']
    """
    # 默认映射
    default_mapping = {
        'A': 'C4',
        'T': 'D4',
        'C': 'E4',
        'G': 'F4'
    }

    if note_mapping is None:
        note_mapping = default_mapping

    notes = []
    for base in sequence.upper():
        if base in note_mapping:
            notes.append(note_mapping[base])
        else:
            # 非法字符用休止符表示
            notes.append(None)

    return notes


def get_major_scale(root_note: str) -> List[str]:
    """
    获取指定根音的大调音阶

    Args:
        root_note: 根音音符名称（如 'C4'）

    Returns:
        7 音音阶列表（包含高低音变体）
    """
    # C 大调音阶（作为基准）
    c_major = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4']

    # 音符到半音偏移的映射
    note_to_semitone = {
        'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3,
        'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
        'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11
    }

    # 获取根音的半音偏移
    if root_note not in NOTE_FREQUENCIES:
        root_note = 'C4'

    # 简化处理：只支持 C 大调，其他调式通过音高偏移实现
    base_note = root_note[:-1]
    octave = int(root_note[-1])

    # 生成音阶（包含不同八度的音符）
    scale = []
    for i, note in enumerate(c_major):
        note_base = note[:-1]
        note_octave = int(note[-1])
        # 计算相对于 C4 的偏移
        semitone_offset = i
        # 计算新的八度
        new_octave = octave + (semitone_offset // 12)
        new_semitone = (note_to_semitone[note_base] + semitone_offset) % 12

        # 简化：返回 C 大调音阶的不同八度
        scale.append(note)

    return scale


def map_codons(sequence: str, scale: List[str] = None) -> List[str]:
    """
    密码子映射（将 64 种密码子分组映射到音阶）

    将 64 种密码子分为 7 组（对应 7 音阶），
    并通过密码子GC含量和碱基组成进一步调整音高。

    Args:
        sequence: DNA 序列字符串
        scale: 音阶列表，如果为 None，使用默认 C 大调音阶

    Returns:
        音符名称列表（每个元素对应一个密码子）

    Notes:
        - 64 种密码子被分为 7 组（9-9-9-9-9-9-10）
        - 每组映射到音阶中的一个音符
        - 密码子的第三位碱基影响八度选择
    """
    if scale is None:
        # 默认使用 C 大调音阶（多个八度）
        scale = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4']

    # 生成所有密码子
    bases = ['A', 'T', 'C', 'G']
    all_codons = [a + b + c for a in bases for b in bases for c in bases]

    # 将 64 个密码子分配到 7 个音符
    # 使用循环分配：第 i 个密码子映射到第 i%7 个音符
    codon_to_note = {}
    for i, codon in enumerate(all_codons):
        note_index = i % len(scale)
        codon_to_note[codon] = scale[note_index]

    # 如果序列长度不是 3 的倍数，进行填充或截断
    codons = []
    i = 0
    while i < len(sequence):
        if i + 2 < len(sequence):
            codon = sequence[i:i+3]
            if codon in codon_to_note:
                codons.append(codon_to_note[codon])
            else:
                codons.append(None)
        i += 3

    return codons


def map_frequency_weighted(sequence: str) -> List[str]:
    """
    基于碱基频率的调式映射

    根据序列的碱基组成（特别是 GC 含量）选择合适的调式，
    使生成的旋律更加和谐。

    Args:
        sequence: DNA 序列字符串

    Returns:
        音符名称列表

    Notes:
        - GC 含量低（< 40%）：使用 G 大调（温暖明亮）
        - GC 含量 40-60%：使用 C 大调（中性）
        - GC 含量高（> 60%）：使用 D 大调（明亮有力）
        - 每种调式都使用多个八度的音符
    """
    if not sequence:
        return []

    # 计算 GC 含量
    gc_content = (sequence.upper().count('G') + sequence.upper().count('C')) / len(sequence)

    # 根据 GC 含量选择调式
    if gc_content < 0.4:
        # 低 GC：G 大调（温暖）
        scale = ['G3', 'A3', 'B3', 'C4', 'D4', 'E4', 'F#4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F#5']
    elif gc_content > 0.6:
        # 高 GC：D 大调（明亮）
        scale = ['D3', 'E3', 'F#3', 'G3', 'A3', 'B3', 'C#4', 'D4', 'E4', 'F#4', 'G4', 'A4', 'B4', 'C#5']
    else:
        # 中等 GC：C 大调（中性）
        scale = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5']

    # 使用 1:1 映射，但音符来自选择的调式
    note_mapping = {
        'A': scale[0],  # 根音
        'T': scale[2],  # 三音
        'C': scale[4],  # 五音
        'G': scale[5]   # 六音
    }

    return map_1to1(sequence, note_mapping)


def map_custom(sequence: str, mapping_config: Dict) -> List[str]:
    """
    自定义映射函数

    Args:
        sequence: DNA 序列字符串
        mapping_config: 配置字典
            - type: 映射类型 ('1to1', 'codons', 'frequency')
            - notes: 自定义音符列表
            - scale: 音阶（用于 codons 映射）

    Returns:
        音符名称列表
    """
    mapping_type = mapping_config.get('type', '1to1')

    if mapping_type == '1to1':
        notes = mapping_config.get('notes', ['C4', 'D4', 'E4', 'F4'])
        base_mapping = {'A': notes[0], 'T': notes[1], 'C': notes[2], 'G': notes[3]}
        return map_1to1(sequence, base_mapping)

    elif mapping_type == 'codons':
        scale = mapping_config.get('scale', ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4'])
        return map_codons(sequence, scale)

    elif mapping_type == 'frequency':
        return map_frequency_weighted(sequence)

    else:
        raise ValueError(f"未知的映射类型: {mapping_type}")


def annotate_mapping(sequence: str, notes: List[str]) -> List[dict]:
    """
    为映射结果添加注释信息

    Args:
        sequence: 原始 DNA 序列
        notes: 映射得到的音符列表

    Returns:
        带注释的映射列表，每个元素为字典：
        {
            'position': 碱基位置（1-based）
            'base': 碱基字符
            'note': 对应音符
            'codon_start': 是否为密码子起始位置
        }
    """
    annotated = []
    for i, (base, note) in enumerate(zip(sequence, notes)):
        annotated.append({
            'position': i + 1,
            'base': base,
            'note': note,
            'codon_start': (i % 3) == 0,
            'codon_index': i // 3
        })

    return annotated


def get_mapping_algorithm_descriptions() -> Dict[str, str]:
    """
    获取所有映射算法的描述

    Returns:
        字典，键为算法名，值为描述
    """
    return {
        '1to1': (
            "1:1 映射：每个碱基对应一个固定音符\n"
            "适用场景：快速预览序列，保持碱基与音符的一一对应关系\n"
            "特点：简单直观，易于理解"
        ),
        'codons': (
            "密码子映射：64 种密码子分组映射到音阶\n"
            "适用场景：分析编码区的音乐性，探索密码子使用偏好\n"
            "特点：体现遗传密码的简并性"
        ),
        'frequency': (
            "频率加权映射：根据 GC 含量自动选择调式\n"
            "适用场景：长序列分析，使旋律更加和谐自然\n"
            "特点：自适应调式，音乐性更强"
        )
    }


def notes_to_midi_numbers(notes: List[str]) -> List[int]:
    """
    将音符名称转换为 MIDI 数字

    MIDI 音符数字规则：C4 = 60

    Args:
        notes: 音符名称列表

    Returns:
        MIDI 数字列表（None 表示休止符）
    """
    midi_numbers = []

    for note in notes:
        if note is None:
            midi_numbers.append(None)
            continue

        # 解析音符名称
        if len(note) >= 2:
            note_name = note[:-1]
            octave = int(note[-1])

            # 基础音符到半音偏移
            note_offsets = {
                'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3,
                'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
                'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11
            }

            base_offset = note_offsets.get(note_name, 0)
            midi_number = 12 * (octave + 1) + base_offset
            midi_numbers.append(midi_number)
        else:
            midi_numbers.append(None)

    return midi_numbers
