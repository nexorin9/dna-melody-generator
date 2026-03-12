"""
命令行工具主入口
支持序列输入、映射选项和输出控制
"""

import argparse
import sys
import os

from src.dna import (
    read_sequence, split_codons, get_sequence_stats,
    get_cds_features, get_non_coding_regions
)
from src.mapping import (
    map_1to1, map_codons, map_frequency_weighted,
    get_mapping_algorithm_descriptions, notes_to_midi_numbers
)
from src.melody import generate_melody, optimize_melody, get_mood_descriptions
from src.midi import notes_to_midi, DEFAULT_TEMPO, midi_number_to_note_name


def get_note_names(notes):
    """获取音符名称列表（过滤 None）"""
    return [n for n in notes if n is not None]


def print_sequence_stats(sequence_id, sequence):
    """打印序列统计信息"""
    stats = get_sequence_stats(sequence)
    print(f"\n序列信息:")
    print(f"  ID: {sequence_id}")
    print(f"  长度: {stats['length']} 碱基")
    print(f"  GC 含量: {stats['gc_content']:.2%}")
    print(f"  密码子数量: {stats['codon_count']}")
    print(f"  碱基组成: A={stats['base_counts']['A']}, T={stats['base_counts']['T']}, "
          f"C={stats['base_counts']['C']}, G={stats['base_counts']['G']}")


def create_melody_from_sequence(
    sequence: str,
    mapping: str = '1to1',
    mood: str = 'neutral',
    target_length: int = 80
) -> list:
    """
    从 DNA 序列创建旋律

    Args:
        sequence: DNA 序列
        mapping: 映射算法 ('1to1', 'codons', 'frequency')
        mood: 情绪风格 ('neutral', 'focused', 'relaxed', 'excited')
        target_length: 目标音符数量

    Returns:
        音符列表
    """
    # 选择映射算法
    if mapping == '1to1':
        notes = map_1to1(sequence)
    elif mapping == 'codons':
        notes = map_codons(sequence)
    elif mapping == 'frequency':
        notes = map_frequency_weighted(sequence)
    else:
        notes = map_1to1(sequence)

    # 生成合理长度的旋律（使用原始序列，而不是音符列表）
    melody = generate_melody(sequence, target_length)

    # 应用 mood 优化
    optimized_melody = optimize_melody(melody, mood)

    return optimized_melody


def main():
    """主函数：解析命令行参数并执行"""
    parser = argparse.ArgumentParser(
        prog='dna-melody',
        description='DNA Melody Generator - 将 DNA 序列转换为音乐旋律'
    )

    parser.add_argument(
        '--sequence',
        '-s',
        type=str,
        help='直接输入 DNA 序列 (例如: --sequence "ATGCGATCG")'
    )

    parser.add_argument(
        '--input',
        '-i',
        type=str,
        help='输入 FASTA 或 GenBank 文件路径'
    )

    parser.add_argument(
        '--mapping',
        '-m',
        type=str,
        default='1to1',
        choices=['1to1', 'codons', 'frequency'],
        help='选择映射算法: 1to1 (默认), codons, frequency'
    )

    parser.add_argument(
        '--mood',
        '-d',
        type=str,
        default='neutral',
        choices=['neutral', 'focused', 'relaxed', 'excited'],
        help='选择旋律风格: neutral (默认), focused, relaxed, excited'
    )

    parser.add_argument(
        '--output',
        '-o',
        type=str,
        default='melody.mid',
        help='输出 MIDI 文件路径 (默认: melody.mid)'
    )

    parser.add_argument(
        '--tempo',
        '-t',
        type=int,
        default=120,
        help='播放速度 (BPM, 默认: 120)'
    )

    parser.add_argument(
        '--length',
        '-l',
        type=int,
        default=80,
        help='目标音符数量 (60-120, 默认: 80)'
    )

    parser.add_argument(
        '--info',
        action='store_true',
        help='只显示序列信息，不生成 MIDI'
    )

    parser.add_argument(
        '--list-mappings',
        action='store_true',
        help='显示所有映射算法的说明'
    )

    parser.add_argument(
        '--list-moods',
        action='store_true',
        help='显示所有 mood 选项的说明'
    )

    parser.add_argument(
        '--version',
        action='store_true',
        help='显示版本信息'
    )

    parser.add_argument(
        '--compare',
        action='store_true',
        help='对比模式：分别生成编码区和非编码区的音乐'
    )

    args = parser.parse_args()

    # 显示版本
    if args.version:
        print("DNA Melody Generator v1.0.0")
        return 0

    # 显示映射算法说明
    if args.list_mappings:
        print("映射算法说明:")
        print("=" * 50)
        for name, desc in get_mapping_algorithm_descriptions().items():
            print(f"\n[{name}]")
            print(desc)
        return 0

    # 显示 mood 说明
    if args.list_moods:
        print("旋律风格说明:")
        print("=" * 50)
        for name, desc in get_mood_descriptions().items():
            print(f"\n[{name}]")
            print(desc)
        return 0

    # 验证输入参数
    if not args.sequence and not args.input:
        print("错误: 需要提供 --sequence 或 --input 参数")
        print("使用 --help 查看帮助信息")
        return 1

    if args.sequence and args.input:
        print("警告: 同时提供了 --sequence 和 --input，优先使用 --sequence")

    # 加载序列
    sequence = None
    sequence_id = "unknown"

    if args.sequence:
        sequence = args.sequence.upper()
        sequence_id = "custom_sequence"
        # 验证序列
        valid_bases = set('ATCG')
        invalid = set(sequence) - valid_bases
        if invalid:
            print(f"警告: 序列包含非法字符: {invalid}")
            sequence = ''.join(b for b in sequence if b in valid_bases)
            if not sequence:
                print("错误: 序列为空或全部为非法字符")
                return 1

    elif args.input:
        try:
            sequences = read_sequence(args.input)
            if len(sequences) == 1:
                sequence_id, sequence = sequences[0]
            else:
                print(f"文件包含 {len(sequences)} 个序列:")
                for i, (sid, seq) in enumerate(sequences):
                    print(f"  {i+1}. {sid} (长度: {len(seq)})")
                choice = input("选择序列编号 (默认 1): ").strip()
                if choice:
                    try:
                        idx = int(choice) - 1
                        if 0 <= idx < len(sequences):
                            sequence_id, sequence = sequences[idx]
                        else:
                            print("无效的选择")
                            return 1
                    except ValueError:
                        print("无效的输入")
                        return 1
                else:
                    sequence_id, sequence = sequences[0]
        except FileNotFoundError:
            print(f"错误: 文件不存在: {args.input}")
            return 1
        except ValueError as e:
            print(f"错误: 文件格式错误: {e}")
            return 1

    # 打印序列信息
    print_sequence_stats(sequence_id, sequence)

    if args.info:
        print("\n--info 模式: 仅显示信息，未生成 MIDI")
        return 0

    # 对比模式
    if args.compare:
        if not args.input:
            print("错误: 对比模式需要使用 --input 参数指定 GenBank 文件")
            return 1
        # 移除输出路径的后缀
        output_prefix = args.output
        if output_prefix.endswith('.mid'):
            output_prefix = output_prefix[:-4]
        return compare_cds_non_coding(args.input, args.mapping, args.mood, args.tempo, output_prefix)

    # 生成旋律
    print(f"\n正在生成旋律...")
    print(f"  映射算法: {args.mapping}")
    print(f"  风格: {args.mood}")
    print(f"  目标长度: {args.length}")
    print(f"  BPM: {args.tempo}")

    try:
        melody = create_melody_from_sequence(
            sequence,
            mapping=args.mapping,
            mood=args.mood,
            target_length=args.length
        )

        # 保存 MIDI 文件
        output_path = args.output
        if not output_path.endswith('.mid'):
            output_path += '.mid'

        if notes_to_midi(melody, output_path, tempo=args.tempo):
            print(f"\nMIDI 文件已保存: {output_path}")

            # 输出统计信息
            midi_notes = notes_to_midi_numbers(melody)
            valid_notes = [n for n in midi_notes if n is not None]

            if valid_notes:
                print(f"\n旋律统计:")
                print(f"  音符数量: {len(valid_notes)}")
                peak_midi = max(valid_notes)
                peak_note = midi_number_to_note_name(peak_midi)
                print(f"  峰值音高: {peak_midi} ({peak_note})")
                print(f"  谷值音高: {min(valid_notes)}")

                # 简单的音高范围计算
                unique_notes = set(valid_notes)
                range_semitones = max(valid_notes) - min(valid_notes)
                print(f"  音高范围: {range_semitones} 半音")
        else:
            print("错误: MIDI 文件保存失败")
            return 1

    except Exception as e:
        print(f"错误: 生成旋律失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


def compare_cds_non_coding(genbank_path: str, mapping: str, mood: str, tempo: int, output_prefix: str):
    """
    对比编码区和非编码区的音乐生成

    Args:
        genbank_path: GenBank 文件路径
        mapping: 映射算法
        mood: 风格
        tempo: BPM
        output_prefix: 输出文件前缀
    """
    from src.midi import notes_to_midi

    print(f"\n对比模式: 分析 GenBank 文件")
    print(f"文件: {genbank_path}")

    # 提取 CDS（编码区）
    print("\n正在提取编码区 (CDS)...")
    cds_features = get_cds_features(genbank_path)
    print(f"找到 {len(cds_features)} 个 CDS 特征")

    # 提取非编码区
    print("\n正在提取非编码区...")
    non_coding = get_non_coding_regions(genbank_path)
    print(f"找到 {len(non_coding)} 个非编码区")

    # 合并 CDS 序列
    all_cds_sequence = ''.join(seq for _, seq, _, _ in cds_features)
    all_non_coding_sequence = ''.join(seq for _, seq, _, _ in non_coding)

    # 生成编码区旋律
    print(f"\n正在生成编码区 (exon) 旋律...")
    exon_melody = create_melody_from_sequence(
        all_cds_sequence,
        mapping=mapping,
        mood=mood,
        target_length=80
    )
    exon_output = output_prefix + "_exon.mid"
    if notes_to_midi(exon_melody, exon_output, tempo=tempo):
        print(f"编码区 MIDI 已保存: {exon_output}")

    # 生成非编码区旋律
    print(f"\n正在生成非编码区 (intron) 旋律...")
    intron_melody = create_melody_from_sequence(
        all_non_coding_sequence,
        mapping=mapping,
        mood=mood,
        target_length=80
    )
    intron_output = output_prefix + "_intron.mid"
    if notes_to_midi(intron_melody, intron_output, tempo=tempo):
        print(f"非编码区 MIDI 已保存: {intron_output}")

    # 打印对比统计
    print("\n" + "=" * 50)
    print("对比统计")
    print("=" * 50)

    exon_stats = {'length': len(all_cds_sequence), 'notes': len(exon_melody)}
    intron_stats = {'length': len(all_non_coding_sequence), 'notes': len(intron_melody)}

    print(f"\n编码区 (Exon):")
    print(f"  序列长度: {exon_stats['length']} 碱基")
    print(f"  音符数量: {exon_stats['notes']}")

    print(f"\n非编码区 (Intron):")
    print(f"  序列长度: {intron_stats['length']} 碱基")
    print(f"  音符数量: {intron_stats['notes']}")

    # 音符数量对比
    print(f"\n音符数量对比:")
    if exon_stats['notes'] > 0 and intron_stats['notes'] > 0:
        ratio = exon_stats['notes'] / intron_stats['notes']
        print(f"  Exon/Intron 比值: {ratio:.2f}")

    # 平均音高（简化计算）
    from src.mapping import notes_to_midi_numbers
    exon_midi = [n for n in notes_to_midi_numbers(exon_melody) if n is not None]
    intron_midi = [n for n in notes_to_midi_numbers(intron_melody) if n is not None]

    if exon_midi and intron_midi:
        exon_avg = sum(exon_midi) / len(exon_midi)
        intron_avg = sum(intron_midi) / len(intron_midi)
        print(f"\n平均音高对比:")
        print(f"  Exon: {exon_avg:.1f}")
        print(f"  Intron: {intron_avg:.1f}")

    # 音程跳跃次数
    def count_jumps(notes, threshold=5):
        count = 0
        for i in range(1, len(notes)):
            if notes[i] is not None and notes[i-1] is not None:
                if abs(notes[i] - notes[i-1]) > threshold:
                    count += 1
        return count

    if exon_midi and intron_midi:
        exon_jumps = count_jumps(exon_midi)
        intron_jumps = count_jumps(intron_midi)
        print(f"\n音程跳跃次数 (>5半音):")
        print(f"  Exon: {exon_jumps}")
        print(f"  Intron: {intron_jumps}")

    return 0


if __name__ == '__main__':
    sys.exit(main())
