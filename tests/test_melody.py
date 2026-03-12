"""
测试旋律优化模块
"""

import unittest
import os
import sys

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from melody import (
    generate_melody, optimize_melody,
    get_mood_descriptions, calculate_melody_statistics,
    trim_melody, repeat_melody, reverse_melody
)


class TestGenerateMelody(unittest.TestCase):
    """测试旋律生成"""

    def test_short_sequence(self):
        """测试短序列（直接传入 DNA 序列）"""
        melody = generate_melody("ATCG", target_length=80)
        self.assertGreater(len(melody), 0)

    def test_long_sequence(self):
        """测试长序列（应采样到目标长度）"""
        long_seq = "ATCG" * 100
        melody = generate_melody(long_seq, target_length=80)
        self.assertGreater(len(melody), 0)

    def test_target_length(self):
        """测试目标长度"""
        melody = generate_melody("ATCG" * 10, target_length=60)
        self.assertGreater(len(melody), 0)

    def test_empty_sequence(self):
        """测试空序列"""
        melody = generate_melody("", target_length=80)
        self.assertEqual(melody, [])


class TestOptimizeMelody(unittest.TestCase):
    """测试旋律优化"""

    def setUp(self):
        """准备测试数据"""
        self.notes = ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4', 'C5']

    def test_neutral_optimize(self):
        """测试 neutral 模式（保持原样）"""
        result = optimize_melody(self.notes, mood='neutral')
        self.assertEqual(result, self.notes)

    def test_relaxed_optimize(self):
        """测试 relaxed 模式（减少音程跳跃）"""
        result = optimize_melody(self.notes, mood='relaxed')
        self.assertEqual(len(result), len(self.notes))

    def test_excited_optimize(self):
        """测试 excited 模式（增加高音比例）"""
        result = optimize_melody(self.notes, mood='excited')
        self.assertEqual(len(result), len(self.notes))

    def test_focused_optimize(self):
        """测试 focused 模式（提升中高频）"""
        result = optimize_melody(self.notes, mood='focused')
        self.assertEqual(len(result), len(self.notes))

    def test_empty_sequence(self):
        """测试空序列"""
        result = optimize_melody([], mood='neutral')
        self.assertEqual(result, [])

    def test_invalid_mood(self):
        """测试无效 mood（应回退到 neutral）"""
        result = optimize_melody(self.notes, mood='invalid')
        self.assertEqual(result, self.notes)


class TestMelodyStatistics(unittest.TestCase):
    """测试旋律统计"""

    def test_basic_statistics(self):
        """测试基本统计"""
        notes = ['C4', 'D4', 'E4']
        stats = calculate_melody_statistics(notes)
        self.assertEqual(stats['total_notes'], 3)
        self.assertEqual(stats['valid_notes'], 3)
        self.assertEqual(stats['unique_notes'], 3)

    def test_with_none_notes(self):
        """测试包含 None 的序列"""
        notes = ['C4', None, 'D4']
        stats = calculate_melody_statistics(notes)
        self.assertEqual(stats['total_notes'], 3)
        self.assertEqual(stats['valid_notes'], 2)

    def test_empty_sequence(self):
        """测试空序列"""
        stats = calculate_melody_statistics([])
        self.assertEqual(stats['total_notes'], 0)
        self.assertEqual(stats['valid_notes'], 0)


class TestMelodyManipulation(unittest.TestCase):
    """测试旋律操作"""

    def test_trim(self):
        """测试裁剪"""
        notes = ['C4', 'D4', 'E4', 'F4', 'G4']
        result = trim_melody(notes, 1, 3)
        self.assertEqual(result, ['D4', 'E4'])

    def test_repeat(self):
        """测试重复"""
        notes = ['C4', 'D4']
        result = repeat_melody(notes, 3)
        self.assertEqual(result, ['C4', 'D4', 'C4', 'D4', 'C4', 'D4'])

    def test_reverse(self):
        """测试反转"""
        notes = ['C4', 'D4', 'E4']
        result = reverse_melody(notes)
        self.assertEqual(result, ['E4', 'D4', 'C4'])


if __name__ == '__main__':
    unittest.main()
