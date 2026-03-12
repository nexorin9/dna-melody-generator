"""
MIDI 文件生成模块
实现音符→MIDI 文件转换和实时播放功能
"""

from typing import List, Optional, Tuple
import struct
import os


# 默认音符相关信息
DEFAULT_TEMPO = 120  # BPM
DEFAULT_TRACK = 0
DEFAULT_CHANNEL = 0
DEFAULT_VELOCITY = 64  # 音量（0-127）
DEFAULT_TIME_QUANTUM = 480  # 每拍的_ticks_数（resolution）


def note_name_to_midi_number(note_name: str) -> Optional[int]:
    """
    将音符名称转换为 MIDI 数字

    MIDI 数字规则：C4 = 60

    Args:
        note_name: 音符名称（如 'C4', 'A4', 'C5'）

    Returns:
        MIDI 数字（0-127），如果音符不存在返回 None
    """
    if note_name is None:
        return None

    # 音符到半音偏移
    note_offsets = {
        'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3,
        'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
        'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11
    }

    try:
        if len(note_name) >= 2:
            note_base = note_name[:-1]
            octave = int(note_name[-1])

            base_offset = note_offsets.get(note_base, 0)
            midi_number = 12 * (octave + 1) + base_offset

            # 确保在有效范围内
            if 0 <= midi_number <= 127:
                return midi_number
        return None
    except (ValueError, IndexError):
        return None


def midi_number_to_note_name(midi_number: int) -> Optional[str]:
    """
    将 MIDI 数字转换为音符名称

    Args:
        midi_number: MIDI 数字（0-127）

    Returns:
        音符名称（如 'C4'），如果无效返回 None
    """
    if not 0 <= midi_number <= 127:
        return None

    note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

    octave = midi_number // 12 - 1
    note_index = midi_number % 12

    return f"{note_names[note_index]}{octave}"


def notes_to_midi_bytes(
    notes: List[Optional[str]],
    tempo: int = DEFAULT_TEMPO,
    resolution: int = DEFAULT_TIME_QUANTUM,
    velocity: int = DEFAULT_VELOCITY
) -> bytes:
    """
    将音符列表转换为 MIDI 文件字节数据

    Args:
        notes: 音符名称列表（None 表示休止符）
        tempo: BPM 速度（默认 120）
        resolution: 每拍的 ticks 数（默认 480）
        velocity: 音量（0-127，默认 64）

    Returns:
        MIDI 文件的字节数据
    """
    # 将 BPM 转换为 MIDI tempo 字节
    # MIDI tempo = 60,000,000 / BPM (microseconds per quarter note)
    midi_tempo = int(60000000 / tempo)

    # 收集所有音符事件
    events = []

    current_time = 0
    for note in notes:
        if note is not None:
            midi_num = note_name_to_midi_number(note)
            if midi_num is not None:
                events.append(('on', current_time, midi_num, velocity))
                events.append(('off', current_time + 480, midi_num, 0))  # 持续一拍
                current_time += 480
        else:
            current_time += 120  # 休止符持续半拍

    # 构建 MIDI 文件
    midi_data = b''

    # 1. 文件头
    midi_data += b'MThd'  # Chunk ID
    midi_data += struct.pack('>I', 6)  # Chunk length
    midi_data += struct.pack('>H', 0)  # Format (0 = single track)
    midi_data += struct.pack('>H', 1)  # Number of tracks
    midi_data += struct.pack('>H', resolution)  # Division

    # 2. 轨迹头
    midi_data += b'MTrk'  # Track Chunk ID

    # 构建轨迹数据
    track_data = b''

    # 设置 tempo 元事件
    track_data += b'\x00'  # Time delta
    track_data += b'\xFF\x51\x03'  # Tempo meta event
    track_data += struct.pack('>I', midi_tempo)[1:4]  # Tempo (3 bytes)

    # 添加音符事件
    prev_time = 0
    for event_type, time, note, vel in events:
        delta = time - prev_time
        prev_time = time

        # 可变长度编码
        delta_bytes = b''
        value = delta
        while value > 0:
            delta_bytes = bytes([value & 0x7F]) + delta_bytes
            value >>= 7

        if not delta_bytes:
            delta_bytes = b'\x00'

        track_data += delta_bytes

        if event_type == 'on':
            track_data += bytes([0x90, note, vel])  # Note on, channel 0
        else:
            track_data += bytes([0x80, note, vel])  # Note off

    # 结束符
    track_data += b'\x00\xFF\x2F\x00'  # End of track

    # 写入轨迹长度
    midi_data += struct.pack('>I', len(track_data))
    midi_data += track_data

    return midi_data


def notes_to_midi(
    notes: List[Optional[str]],
    output_path: str,
    tempo: int = DEFAULT_TEMPO,
    velocity: int = DEFAULT_VELOCITY
) -> bool:
    """
    将音符列表保存为 MIDI 文件

    Args:
        notes: 音符名称列表
        output_path: 输出文件路径
        tempo: BPM 速度（默认 120）
        velocity: 音量（0-127，默认 64）

    Returns:
        True 如果成功保存
    """
    try:
        midi_bytes = notes_to_midi_bytes(notes, tempo, DEFAULT_TIME_QUANTUM, velocity)

        with open(output_path, 'wb') as f:
            f.write(midi_bytes)

        return True
    except Exception as e:
        print(f"MIDI 文件保存失败: {e}")
        return False


def midi_bytes_to_notes(midi_bytes: bytes) -> List[Tuple[int, int, int]]:
    """
    从 MIDI 字节数据中提取音符信息

    Args:
        midi_bytes: MIDI 文件的字节数据

    Returns:
        音符事件列表：[(time, note_number, velocity), ...]
    """
    notes = []
    pos = 0

    # 跳过文件头
    if midi_bytes[pos:pos+4] != b'MThd':
        return notes

    header_len = struct.unpack('>I', midi_bytes[4:8])[0]
    pos += 8 + header_len

    # 解析轨迹
    while pos < len(midi_bytes):
        if midi_bytes[pos:pos+4] != b'MTrk':
            pos += 1
            continue

        track_len = struct.unpack('>I', midi_bytes[pos+4:pos+8])[0]
        pos += 8

        track_data = midi_bytes[pos:pos+track_len]
        pos += track_len

        # 解析轨迹事件
        time = 0
        i = 0
        while i < len(track_data):
            # 可变长度时间
            delta = 0
            while i < len(track_data):
                byte = track_data[i]
                i += 1
                delta = (delta << 7) | (byte & 0x7F)
                if not (byte & 0x80):
                    break

            time += delta

            if i >= len(track_data):
                break

            event = track_data[i]

            if event == 0xFF:
                # 元事件
                if i + 1 < len(track_data):
                    meta_type = track_data[i + 1]
                i += 2
                while i < len(track_data) and track_data[i] & 0x80:
                    i += 1
                i += 1  # 跳过数据长度

            elif event == 0xF8:
                # MIDI 时间消息
                i += 1

            elif event & 0x80:
                # 音符事件
                if event & 0xF0 == 0x90:  # Note on
                    if i + 2 < len(track_data):
                        note = track_data[i + 1]
                        velocity = track_data[i + 2]
                        if velocity > 0:
                            notes.append((time, note, velocity))
                    i += 3

                elif event & 0xF0 == 0x80:  # Note off
                    i += 3

                else:
                    i += 1

            else:
                i += 1

    return notes


class MIDIPlayer:
    """MIDI 播放器基类"""

    def __init__(self, tempo: int = DEFAULT_TEMPO):
        """
        初始化播放器

        Args:
            tempo: BPM 速度（默认 120）
        """
        self.tempo = tempo
        self.is_playing = False
        self.current_note = 0

    def play(self, notes: List[Optional[str]]) -> None:
        """
        播放音符列表

        Args:
            notes: 音符名称列表
        """
        raise NotImplementedError("子类必须实现 play 方法")

    def stop(self) -> None:
        """停止播放"""
        self.is_playing = False

    def set_tempo(self, tempo: int) -> None:
        """设置播放速度"""
        self.tempo = tempo


if __name__ == "__main__":
    # 示例用法
    test_notes = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5']
    midi_bytes = notes_to_midi_bytes(test_notes, tempo=120)

    print(f"生成的 MIDI 大小: {len(midi_bytes)} 字节")
    print(f"音符数量: {len(test_notes)}")

    # 保存到文件
    if notes_to_midi(test_notes, "test_output.mid", tempo=120):
        print("MIDI 文件已保存: test_output.mid")
