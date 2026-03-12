"""
旋律生成与优化模块
实现从长序列生成合理长度旋律，并支持 Mood 优化
"""

from typing import List, Tuple, Optional, Dict
import random


def generate_melody(sequence: str, target_length: int = 80) -> List[str]:
    """
    从长序列采样为合理长度旋律

    Args:
        sequence: DNA 序列字符串
        target_length: 目标音符数量（默认 80，范围 60-120）

    Returns:
        音符名称列表

    Notes:
        - 对于长序列，采用滑动窗口采样
        - 优先保留序列的多样性
        - 自动截断或扩展到目标长度
    """
    # 首先将序列映射为音符
    from src.mapping import map_1to1
    all_notes = map_1to1(sequence)

    if not all_notes:
        return []

    current_length = len(all_notes)

    if current_length <= target_length:
        # 序列较短，复制扩展或直接返回
        if current_length < target_length // 3:
            # 非常短的序列，循环扩展
            repeats = (target_length // current_length) + 1
            all_notes = (all_notes * repeats)[:target_length]
        else:
            # 适中长度，直接返回（或轻微扩展）
            all_notes = all_notes + all_notes[:target_length - current_length]

        return all_notes

    # 序列较长，采用滑动窗口采样
    # 计算采样步长
    step = current_length / target_length

    sampled_notes = []
    for i in range(target_length):
        start_idx = int(i * step)
        end_idx = int((i + 1) * step)

        # 从窗口中随机选择一个音符
        if end_idx > start_idx:
            choice_idx = random.randint(start_idx, end_idx - 1)
        else:
            choice_idx = start_idx

        # 确保索引有效
        choice_idx = min(choice_idx, current_length - 1)
        sampled_notes.append(all_notes[choice_idx])

    return sampled_notes


def optimize_melody(notes: List[str], mood: str = 'neutral') -> List[str]:
    """
    根据 Mood 参数优化旋律

    Args:
        notes: 原始音符列表
        mood: 旋律风格
            - 'neutral': 保持原始音符顺序，最小修改
            - 'focused': 增加中高频比例，节奏稳定
            - 'relaxed': 减少音程跳跃（≤3 半音），平缓流畅
            - 'excited': 增加节奏变化和高音比例

    Returns:
        优化后的音符列表

    Notes:
        - 每个 mood 有特定的优化策略
        - 保持旋律的可听性
        - 避免过度修改原始信息
    """
    if not notes:
        return []

    # 移除休止符进行优化
    valid_notes = [(i, n) for i, n in enumerate(notes) if n is not None]
    if not valid_notes:
        return notes

    if mood == 'neutral':
        return _neutral_optimize(notes)

    elif mood == 'focused':
        return _focused_optimize(notes)

    elif mood == 'relaxed':
        return _relaxed_optimize(notes)

    elif mood == 'excited':
        return _excited_optimize(notes)

    else:
        # 默认使用 neutral
        return _neutral_optimize(notes)


def _neutral_optimize(notes: List[str]) -> List[str]:
    """
    Neutral 模式：保持原始音符顺序，最小修改
    """
    return notes.copy()


def _focused_optimize(notes: List[str]) -> List[str]:
    """
    Focused 模式：增加中高频比例，节奏稳定
    """
    optimized = []
    high_notes = {'E4', 'F4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G5'}
    mid_notes = {'C4', 'D4', 'E4', 'F4', 'G4', 'A4'}

    for note in notes:
        if note is None:
            optimized.append(None)
            continue

        # 如果是低音，有一定概率提升到中音
        if note in {'C3', 'D3', 'E3', 'F3', 'G3', 'A3', 'B3'}:
            if random.random() < 0.6:
                note = random.choice(list(mid_notes))

        optimized.append(note)

    return optimized


def _relaxed_optimize(notes: List[str]) -> List[str]:
    """
    Relaxed 模式：减少音程跳跃（≤3 半音），平缓流畅
    """
    if not notes:
        return []

    # 音符到半音偏移的映射
    note_to_semitone = {
        'C3': 0, 'C4': 12, 'C5': 24,
        'C#3': 1, 'C#4': 13, 'C#5': 25,
        'D3': 2, 'D4': 14, 'D5': 26,
        'D#3': 3, 'D#4': 15, 'D#5': 27,
        'E3': 4, 'E4': 16, 'E5': 28,
        'F3': 5, 'F4': 17, 'F5': 29,
        'F#3': 6, 'F#4': 18, 'F#5': 30,
        'G3': 7, 'G4': 19, 'G5': 31,
        'G#3': 8, 'G#4': 20, 'G#5': 32,
        'A3': 9, 'A4': 21, 'A5': 33,
        'A#3': 10, 'A#4': 22, 'A#5': 34,
        'B3': 11, 'B4': 23, 'B5': 35
    }

    semitone_to_note = {v: k for k, v in note_to_semitone.items()}

    # 获取所有出现过的音符
    existing_notes = set(n for n in notes if n is not None)

    # 为每个八度建立映射
    octaves = [3, 4, 5]
    base_notes = ['C', 'D', 'E', 'F', 'G', 'A', 'B']

    # 建立本地音符表（只包含序列中出现的音符及其八度）
    local_notes = []
    for note in existing_notes:
        if note is None:
            continue
        if note[-1] in '345':
            base = note[:-1]
            octave = int(note[-1])
            if base in base_notes and octave in octaves:
                local_notes.append(note)

    if not local_notes:
        local_notes = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4']

    # 转换为半音列表
    local_semitones = [note_to_semitone.get(n, 12) for n in local_notes]

    optimized = []
    prev_semitone = 12  # 从 C4 开始

    for note in notes:
        if note is None:
            optimized.append(None)
            prev_semitone = 12
            continue

        current_semitone = note_to_semitone.get(note, 12)

        # 计算音程跳跃
        semitone_diff = abs(current_semitone - prev_semitone)

        if semitone_diff > 3:  # 大于 3 半音，需要调整
            # 找到最近的本地音符
            best_note = None
            best_diff = float('inf')

            for semitone in local_semitones:
                diff = abs(semitone - prev_semitone)
                if diff <= 3 and diff < best_diff:
                    best_diff = diff
                    best_note = semitone_to_note.get(semitone)

            if best_note:
                optimized.append(best_note)
                prev_semitone = semitone
            else:
                # 如果找不到合适音符，降低音程
                lower_note = semitone_to_note.get(prev_semitone - 2)
                if lower_note:
                    optimized.append(lower_note)
                    prev_semitone = prev_semitone - 2
                else:
                    optimized.append(note)
                    prev_semitone = current_semitone
        else:
            optimized.append(note)
            prev_semitone = current_semitone

    return optimized


def _excited_optimize(notes: List[str]) -> List[str]:
    """
    Excited 模式：增加节奏变化和高音比例
    """
    optimized = []
    high_notes = {'E4', 'F4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5', 'C6'}
    mid_high_notes = {'C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5', 'D5', 'E5'}

    for note in notes:
        if note is None:
            optimized.append(None)
            continue

        # 提升音调
        if note in {'C3', 'D3', 'E3', 'F3', 'G3', 'A3', 'B3'}:
            # 低音提升到中高音
            if random.random() < 0.7:
                note = random.choice(list(mid_high_notes))

        # 增加高音比例
        elif note in mid_high_notes:
            if random.random() < 0.3:
                note = random.choice(list(high_notes))

        optimized.append(note)

    return optimized


def get_mood_descriptions() -> Dict[str, str]:
    """
    获取所有 mood 选项的描述

    Returns:
        字典，键为 mood 名称，值为描述
    """
    return {
        'neutral': (
            "Neutral（中性）模式\n"
            "特点：保持原始音符顺序，minimal 修改\n"
            "适用场景：科学分析，保留原始序列特征"
        ),
        'focused': (
            "Focused（专注）模式\n"
            "特点：提升中高频音符比例，节奏稳定\n"
            "适用场景：工作背景音乐，集中注意力"
        ),
        'relaxed': (
            "Relaxed（放松）模式\n"
            "特点：减少音程跳跃（≤3 半音），平缓流畅\n"
            "适用场景：冥想、睡眠音乐、放松"
        ),
        'excited': (
            "Excited（兴奋）模式\n"
            "特点：增加高音比例和节奏变化\n"
            "适用场景：活跃氛围、运动背景音乐"
        )
    }


def detect_melody_peak(notes: List[str]) -> float:
    """
    检测旋律的峰值音高

    Args:
        notes: 音符列表

    Returns:
        峰值音高（MIDI 数字），如果无音符返回 0
    """
    if not notes:
        return 0

    from src.mapping import notes_to_midi_numbers
    midi_numbers = notes_to_midi_numbers(notes)
    valid_numbers = [n for n in midi_numbers if n is not None]

    return max(valid_numbers) if valid_numbers else 0


def detect_melody_valley(notes: List[str]) -> float:
    """
    检测旋律的谷值音高

    Args:
        notes: 音符列表

    Returns:
        谷值音高（MIDI 数字），如果无音符返回 0
    """
    if not notes:
        return 0

    from src.mapping import notes_to_midi_numbers
    midi_numbers = notes_to_midi_numbers(notes)
    valid_numbers = [n for n in midi_numbers if n is not None]

    return min(valid_numbers) if valid_numbers else 0


def calculate_melody_statistics(notes: List[str]) -> dict:
    """
    计算旋律的统计信息

    Args:
        notes: 音符列表

    Returns:
        字典包含统计信息：
        - total_notes: 总音符数
        - valid_notes: 有效音符数
        - peak: 峰值音高
        - valley: 谷值音高
        - range: 音高范围
        - unique_notes: 独特音符数
        - repeat_count: 重复音符数
    """
    from src.mapping import notes_to_midi_numbers

    if not notes:
        return {
            'total_notes': 0,
            'valid_notes': 0,
            'peak': 0,
            'valley': 0,
            'range': 0,
            'unique_notes': 0,
            'repeat_count': 0
        }

    midi_numbers = notes_to_midi_numbers(notes)
    valid_numbers = [n for n in midi_numbers if n is not None]

    valid_notes_list = [n for n in notes if n is not None]

    return {
        'total_notes': len(notes),
        'valid_notes': len(valid_numbers),
        'peak': detect_melody_peak(notes),
        'valley': detect_melody_valley(notes),
        'range': detect_melody_peak(notes) - detect_melody_valley(notes),
        'unique_notes': len(set(valid_notes_list)),
        'repeat_count': len(valid_notes_list) - len(set(valid_notes_list))
    }


def trim_melody(notes: List[str], start: int = 0, end: Optional[int] = None) -> List[str]:
    """
    裁剪旋律片段

    Args:
        notes: 音符列表
        start: 起始位置（0-based）
        end: 结束位置（0-based，None 表示到末尾）

    Returns:
        裁剪后的音符列表
    """
    return notes[start:end]


def repeat_melody(notes: List[str], times: int = 2) -> List[str]:
    """
    重复旋律

    Args:
        notes: 音符列表
        times: 重复次数

    Returns:
        重复后的音符列表
    """
    return notes * times


def reverse_melody(notes: List[str]) -> List[str]:
    """
    反转旋律

    Args:
        notes: 音符列表

    Returns:
        反转后的音符列表
    """
    return notes[::-1]


def randomize_melody(notes: List[str], strength: float = 0.5) -> List[str]:
    """
    随机化旋律（保留基本结构）

    Args:
        notes: 音符列表
        strength: 随机化强度（0.0-1.0）

    Returns:
        随机化后的音符列表
    """
    if strength <= 0:
        return notes.copy()

    result = []
    for note in notes:
        if note is None or random.random() > strength:
            result.append(note)
        else:
            # 随机替换为相邻音符
            from src.mapping import NOTE_NAMES
            idx = NOTE_NAMES.index(note) if note in NOTE_NAMES else 0
            new_idx = max(0, min(len(NOTE_NAMES) - 1, idx + random.randint(-2, 2)))
            result.append(NOTE_NAMES[new_idx])

    return result
