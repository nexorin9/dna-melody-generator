# DNA Melody Generator

Map DNA sequences (ATCG) to musical melodies, exploring the differences in musical style between coding and non-coding regions.

![DNA Melody](https://images.unsplash.com/photo-1530766804629-5296847c9755?w=800)

## Introduction

DNA Melody Generator is an artistic and scientific project that transforms biological genetic information into music. It uses advanced bioinformatics techniques to map the nucleotide bases (A, T, C, G) in DNA sequences to musical notes, generating unique melodies.

Key Features:
- **Multiple Mapping Algorithms**: 1:1 mapping, codon mapping, frequency-weighted mapping
- **Melody Optimization**: Supports four mood styles: neutral, focused, relaxed, excited
- **Coding Region Comparison**: Compare musical differences between exons (coding regions) and introns (non-coding regions)
- **MIDI Output**: Generate standard MIDI files with real-time playback support

## Tech Stack

- **Biopython**: Biosequence parsing (FASTA, GenBank formats)
- **Mido**: MIDI file generation and processing
- **Simpleaudio**: Real-time audio playback

## Installation

```bash
# Clone the project
cd dna-melody-generator

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Dependency Notes

- **biopython >= 1.79**: Parse DNA sequences in FASTA and GenBank formats
- **mido >= 1.2.10**: Generate and process MIDI files
- **simpleaudio >= 1.0**: Real-time playback of generated melodies (Linux/Mac only)

> Note: Windows users who need playback functionality may need to install [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/) or use the MIDI export feature.

## Quick Start

### Basic Usage

```bash
# Direct DNA sequence input
python -m app.cli --sequence "ATGCGATCGATCGATCG"

# Generate MIDI from FASTA file
python -m app.cli --input data/test_sequences/hbb.fasta --output melody.mid

# Use codon mapping algorithm
python -m app.cli --sequence "ATGCGATCG" --mapping codons --output result.mid

# Generate relaxed mood melody
python -m app.cli --sequence "ATGCGATCGATCG" --mood relaxed --output calm.mid
```

### CLI Arguments

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--sequence` | Direct DNA sequence input | `--sequence "ATGCGATCG"` |
| `--input` | Input FASTA/GenBank file | `--input sequence.fasta` |
| `--mapping` | Select mapping algorithm | `--mapping codons` (1to1/codons/frequency) |
| `--mood` | Select melody style | `--mood relaxed` (neutral/focused/relaxed/excited) |
| `--output` | Output MIDI file path | `--output melody.mid` |
| `--compare` | Compare coding vs non-coding regions | `--compare --input sequence.gb` |

## Project Structure

```
dna-melody-generator/
├── src/                 # Core library
│   ├── __init__.py
│   ├── dna.py          # DNA sequence parsing module
│   ├── mapping.py      # Note mapping algorithms
│   ├── melody.py       # Melody generation and optimization
│   └── midi.py         # MIDI file generation
├── app/                 # Application layer
│   ├── __init__.py
│   └── cli.py          # CLI entry point
├── data/                # Data files
│   ├── test_sequences/ # Test sequences
│   └── examples/       # Example files
├── tests/               # Unit tests
│   ├── __init__.py
│   ├── test_dna.py
│   ├── test_mapping.py
│   └── test_melody.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Mapping Algorithms

### 1:1 Mapping (simple)
Most direct mapping approach:
- A → C (middle C)
- T → D (D above middle C)
- C → E (E above middle C)
- G → F (F above middle C)

### Codon Mapping (codons)
Groups all 64 codons into 7-scale notes, considering codon biological properties.

### Frequency-Weighted Mapping (frequency)
Automatically selects an appropriate scale based on sequence base frequency for a more harmonious melody.

## Mood Optimization Modes

| Mode | Characteristics | Use Cases |
|------|-----------------|-----------|
| neutral | Maintains original note order, minimal changes | Scientific analysis |
| focused | Increases mid-to-high frequency ratio, stable rhythm | Background music for focused work |
| relaxed | Reduces interval leaps (≤3 semitones), smooth and gentle | Relaxation, meditation |
| excited | Increases rhythmic variation and high-note ratio | Energetic atmosphere |

## Comparison Mode

Use the `--compare` parameter to generate music for both coding and non-coding regions simultaneously:

```bash
python -m app.cli --input gene.gb --compare --output gene
# Generates: gene_exon.mid (coding region) and gene_intron.mid (non-coding region)
```

## Research Value

This project explores:
1. Correlation between DNA sequence patterns and musical structure
2. Differences in musical characteristics between coding regions (exons) and non-coding regions (introns)
3. Interdisciplinary integration of bioinformatics and art creation

## License

MIT License

---

## Support the Author

If you find this project helpful, feel free to show your support!

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Coin | Address |
|------|---------|
| BTC | `bc1qc0f5tv577yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
