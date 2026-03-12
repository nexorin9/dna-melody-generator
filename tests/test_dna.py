"""
测试 DNA 序列解析模块
"""

import unittest
import os
import sys
import tempfile

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from dna import (
    validate_sequence, load_fasta, load_genbank,
    split_codons, get_gc_content, get_sequence_stats,
    get_cds_features, get_non_coding_regions
)


class TestValidateSequence(unittest.TestCase):
    """测试序列验证功能"""

    def test_valid_sequence(self):
        """测试合法序列"""
        self.assertTrue(validate_sequence("ATCG"))
        self.assertTrue(validate_sequence("ATGCGATCG"))
        self.assertTrue(validate_sequence("atcg"))  # 小写
        self.assertTrue(validate_sequence("ATGCGATCGatcg"))

    def test_invalid_sequence(self):
        """测试非法序列"""
        self.assertFalse(validate_sequence("ATXG"))  # X 是非法字符
        self.assertFalse(validate_sequence("ATCG123"))  # 包含数字

    def test_empty_sequence(self):
        """测试空序列（空序列没有非法字符，视为合法）"""
        self.assertTrue(validate_sequence(""))


class TestSplitCodons(unittest.TestCase):
    """测试密码子分割功能"""

    def test_exact_codons(self):
        """测试精确的密码子序列"""
        result = split_codons("ATGCGATCG")
        self.assertEqual(result, ["ATG", "CGA", "TCG"])

    def test_multiple_of_three(self):
        """测试长度是 3 的倍数"""
        result = split_codons("ATGCGATCGATG")
        self.assertEqual(result, ["ATG", "CGA", "TCG", "ATG"])

    def test_not_multiple_of_three(self):
        """测试长度不是 3 的倍数"""
        result = split_codons("ATGCGA")  # 长度 6，是 3 的倍数
        self.assertEqual(result, ["ATG", "CGA"])

        result = split_codons("ATGCG")  # 长度 5
        self.assertEqual(result, ["ATG", "CG"])

    def test_empty_sequence(self):
        """测试空序列"""
        result = split_codons("")
        self.assertEqual(result, [])

    def test_single_base(self):
        """测试单个碱基"""
        result = split_codons("A")
        self.assertEqual(result, ["A"])


class TestGetGCContent(unittest.TestCase):
    """测试 GC 含量计算"""

    def test_high_gc(self):
        """测试高 GC 含量"""
        result = get_gc_content("GGCCGGCC")
        self.assertEqual(result, 1.0)

    def test_low_gc(self):
        """测试低 GC 含量"""
        result = get_gc_content("AAAATTTT")
        self.assertEqual(result, 0.0)

    def test_medium_gc(self):
        """测试中等 GC 含量"""
        result = get_gc_content("ATGCGCAT")
        # G: 2, C: 2, total: 4, length: 8, GC: 0.5
        self.assertEqual(result, 0.5)

    def test_empty_sequence(self):
        """测试空序列"""
        result = get_gc_content("")
        self.assertEqual(result, 0.0)


class TestGetSequenceStats(unittest.TestCase):
    """测试序列统计功能"""

    def test_basic_stats(self):
        """测试基本统计信息"""
        stats = get_sequence_stats("ATGCGCAT")
        self.assertEqual(stats['length'], 8)
        self.assertEqual(stats['gc_content'], 0.5)
        # A:2, T:2, C:2, G:2
        self.assertEqual(stats['base_counts']['A'], 2)
        self.assertEqual(stats['base_counts']['T'], 2)
        self.assertEqual(stats['base_counts']['C'], 2)
        self.assertEqual(stats['base_counts']['G'], 2)
        self.assertEqual(stats['codon_count'], 3)  # ceil(8/3) = 3

    def test_empty_sequence(self):
        """测试空序列"""
        stats = get_sequence_stats("")
        self.assertEqual(stats['length'], 0)
        self.assertEqual(stats['gc_content'], 0.0)
        self.assertEqual(stats['codon_count'], 0)


class TestLoadFasta(unittest.TestCase):
    """测试 FASTA 文件加载"""

    def setUp(self):
        """创建临时文件"""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """清理临时文件"""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_single_sequence(self):
        """测试单个序列"""
        fasta_content = """>seq1
ATGCGATCG
"""
        filepath = os.path.join(self.temp_dir, "test.fasta")
        with open(filepath, 'w') as f:
            f.write(fasta_content)

        sequences = load_fasta(filepath)
        self.assertEqual(len(sequences), 1)
        self.assertEqual(sequences[0][0], "seq1")
        self.assertEqual(sequences[0][1], "ATGCGATCG")

    def test_multiple_sequences(self):
        """测试多个序列"""
        fasta_content = """>seq1
ATGCGA
>seq2
TCGATC
"""
        filepath = os.path.join(self.temp_dir, "test.fasta")
        with open(filepath, 'w') as f:
            f.write(fasta_content)

        sequences = load_fasta(filepath)
        self.assertEqual(len(sequences), 2)
        self.assertEqual(sequences[0], ("seq1", "ATGCGA"))
        self.assertEqual(sequences[1], ("seq2", "TCGATC"))

    def test_sequence_with_numbers(self):
        """测试包含数字的序列（应报错）"""
        fasta_content = """>seq1
123ATGCGA456
"""
        filepath = os.path.join(self.temp_dir, "test.fasta")
        with open(filepath, 'w') as f:
            f.write(fasta_content)

        with self.assertRaises(ValueError):
            load_fasta(filepath)

    def test_file_not_found(self):
        """测试文件不存在"""
        with self.assertRaises(FileNotFoundError):
            load_fasta("/nonexistent/file.fasta")


class TestLoadGenBank(unittest.TestCase):
    """测试 GenBank 文件加载"""

    def setUp(self):
        """创建临时文件"""
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        """清理临时文件"""
        import shutil
        shutil.rmtree(self.temp_dir)

    def test_basic_genbank(self):
        """测试基本 GenBank 格式"""
        genbank_content = """LOCUS       TESTSEQ            10 bp    DNA             PLN 01-JAN-2020
DEFINITION  Test sequence
ACCESSION   XYZ123
VERSION     XYZ123.1
KEYWORDS    .
SOURCE      .
  ORGANISM  .
REFERENCE   1
  AUTHORS .
  TITLE   .
  JOURNAL .
FEATURES             Location/Qualifiers
ORIGIN
        1 atgcgatcga
//
"""
        filepath = os.path.join(self.temp_dir, "test.gb")
        with open(filepath, 'w') as f:
            f.write(genbank_content)

        sequences = load_genbank(filepath)
        self.assertEqual(len(sequences), 1)
        # LOCUS 行的第一个字段是 TESTSEQ
        self.assertEqual(sequences[0][0], "TESTSEQ")  # sequence_id
        self.assertEqual(sequences[0][1], "ATGCGATCGA")  # sequence


if __name__ == '__main__':
    unittest.main()
