"""
测试音符映射算法
"""

import unittest
import os
import sys

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from mapping import (
    map_1to1, map_codons, map_frequency_weighted,
    get_note_frequency, notes_to_midi_numbers,
    map_custom, get_mapping_algorithm_descriptions
)


class TestMap1to1(unittest.TestCase):
    """测试 1:1 映射"""

    def test_default_mapping(self):
        """测试默认映射"""
        result = map_1to1("ATCG")
        self.assertEqual(result, ['C4', 'D4', 'E4', 'F4'])

    def test_all_bases(self):
        """测试所有碱基"""
        result = map_1to1("AATTCCGG")
        self.assertEqual(result, ['C4', 'C4', 'D4', 'D4', 'E4', 'E4', 'F4', 'F4'])

    def test_lowercase(self):
        """测试小写碱基"""
        result = map_1to1("atcg")
        self.assertEqual(result, ['C4', 'D4', 'E4', 'F4'])

    def test_custom_mapping(self):
        """测试自定义映射"""
        custom = {'A': 'G4', 'T': 'A4', 'C': 'E4', 'G': 'C4'}
        result = map_1to1("ATCG", custom)
        self.assertEqual(result, ['G4', 'A4', 'E4', 'C4'])

    def test_empty_sequence(self):
        """测试空序列"""
        result = map_1to1("")
        self.assertEqual(result, [])


class TestMapCodons(unittest.TestCase):
    """测试密码子映射"""

    def test_basic_codons(self):
        """测试基本密码子映射"""
        # 64 种密码子映射到 7 个音符
        result = map_codons("ATGCGA")
        self.assertEqual(len(result), 2)  # 2 个密码子
        self.assertIn(result[0], ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4'])
        self.assertIn(result[1], ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4'])

    def test_custom_scale(self):
        """测试自定义音阶"""
        scale = ['G3', 'A3', 'B3', 'C4', 'D4', 'E4', 'F#4']
        result = map_codons("ATGCGA", scale)
        self.assertIn(result[0], scale)
        self.assertIn(result[1], scale)

    def test_length_not_multiple_of_three(self):
        """测试长度不是 3 的倍数"""
        result = map_codons("ATGCG")  # 5 个碱基
        # 只处理完整的密码子
        self.assertEqual(len(result), 1)


class TestMapFrequencyWeighted(unittest.TestCase):
    """测试频率加权映射"""

    def test_low_gc(self):
        """测试低 GC 含量（使用 G 大调）"""
        result = map_frequency_weighted("AAAATTTT")
        # 低 GC 应使用 G 大调
        for note in result:
            self.assertIn(note, ['G3', 'A3', 'B3', 'C4', 'D4', 'E4', 'F#4',
                                'G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F#5'])

    def test_high_gc(self):
        """测试高 GC 含量（使用 D 大调）"""
        result = map_frequency_weighted("GGCCGGCC")
        # 高 GC 应使用 D 大调
        for note in result:
            self.assertIn(note, ['D3', 'E3', 'F#3', 'G3', 'A3', 'B3', 'C#4',
                                'D4', 'E4', 'F#4', 'G4', 'A4', 'B4', 'C#5'])

    def test_medium_gc(self):
        """测试中等 GC 含量（使用 C 大调）"""
        result = map_frequency_weighted("ATGCGCAT")
        # 中等 GC 应使用 C 大调
        for note in result:
            self.assertIn(note, ['C4', 'D4', 'E4', 'F4', 'G4', 'A4', 'B4',
                                'C5', 'D5', 'E5', 'F5', 'G5', 'A5', 'B5'])

    def test_empty_sequence(self):
        """测试空序列"""
        result = map_frequency_weighted("")
        self.assertEqual(result, [])


class TestMidiNumbers(unittest.TestCase):
    """测试 MIDI 数字转换"""

    def test_note_to_midi(self):
        """测试音符到 MIDI 数字转换"""
        # C4 = 60, C5 = 72
        numbers = notes_to_midi_numbers(['C4', 'C5', 'A4'])
        self.assertEqual(numbers[0], 60)  # C4
        self.assertEqual(numbers[1], 72)  # C5
        self.assertEqual(numbers[2], 69)  # A4

    def test_none_note(self):
        """测试 None 音符"""
        numbers = notes_to_midi_numbers([None])
        self.assertIsNone(numbers[0])

    def test_empty_list(self):
        """测试空列表"""
        numbers = notes_to_midi_numbers([])
        self.assertEqual(numbers, [])


class TestGetDescription(unittest.TestCase):
    """测试描述获取"""

    def test_mapping_descriptions(self):
        """测试映射算法描述"""
        descriptions = get_mapping_algorithm_descriptions()
        self.assertIn('1to1', descriptions)
        self.assertIn('codons', descriptions)
        self.assertIn('frequency', descriptions)


if __name__ == '__main__':
    unittest.main()
