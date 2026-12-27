# Walking Bass Generator

A zero-dependency Python CLI tool that generates realistic jazz/swing walking bass lines from chord progressions, outputting both readable note names (with octaves) and playable Standard MIDI Files (`.mid`).

## Features

- **Musically Aware Generation:** Applies standard jazz walking bass conventions:
  - Roots and chord inversions on strong beats (Beats 1 and 3).
  - Stepwise scalar motion, arpeggiated lines, dominant leaps, enclosures, and chromatic approaches on Beat 4.
  - Harmonic validation for descending chromatic approaches (allowed only when functional to the current harmony, such as the `b9` on dominant chords).
  - Smooth register transitions and melodic wave motion on static/modal vamps (e.g., *So What* style).
- **Zero External Dependencies:** Pure Python 3 standard library implementation—no `pip` packages required, including built-in Standard MIDI File (SMF Format 0) export.
- **Customizable Feel & Complexity:** Control the probability of non-chord tones on odd beats (`--nct`), tempo (`--bpm`), and chorus repetitions (`--repeats`).

## Project Structure

```text
.
├── walking.py       # CLI entry point and argument parser
├── bass_engine.py   # Walking bass line generation logic
├── harmony.py       # Chord definitions, note mapping, and progression parser
├── midi_utils.py    # Pure-Python Standard MIDI File (SMF) writer
├── LICENSE          # MIT License
└── README.md
```

## Requirements

- **Python 3.7+** (uses only standard library modules: `argparse`, `random`, `re`, `struct`).

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com<your-username>/<your-repo-name>.git
   cd <your-repo-name>
   ```
2. Make the main script executable (Linux/macOS):
   ```bash
   chmod +x walking.py
   ```

## Usage

### Basic Text Output
Generate a 4-bar ii-V-I progression (`%` repeats the previous bar's chord):
```bash
./walking.py --chords "Dm7 | G7 | Cmaj7 | %"
```
Example output:
```text
D2 F2 A2 Ab2 | G2 B2 D3 Db3 | C3 B2 A2 G2 | C2 E2 G2 Eb2
```

### Export to MIDI
Generate a `.mid` file with Acoustic Bass patch (GM #32), centered panning, and swing-style dynamics:
```bash
./walking.py --chords "Dm7 | G7 | Cmaj7 | %" --midi ii_v_i.mid --bpm 130
```

### Multi-Chorus & Modal Vamps
Generate 2 choruses of an 8-bar modal vamp with 50% non-chord tone probability on odd beats:
```bash
./walking.py --chords "Dm7 | % | % | % | % | % | % | %" --nct 50 --repeats 2 --bpm 140 --midi sowhat.mid
```

## CLI Options

| Option | Required | Default | Description |
| :--- | :---: | :---: | :--- |
| `--chords` | Yes | — | Chord progression separated by `\|` (use `%` to repeat the previous chord). |
| `--midi` | No | `None` | Output filename to export a Standard MIDI File (e.g., `output.mid`). |
| `--bpm` | No | `120` | Tempo in Beats Per Minute for the exported MIDI file. |
| `--nct` | No | `100` | Probability (`0`–`100`) of using non-chord tones on odd beats (1 & 3). `0` enforces strict chord tones. |
| `--repeats` | No | `1` | Number of consecutive choruses/repetitions to generate. |

## Supported Chord Qualities

- **Major:** `maj7`, `maj6`, `6`, `maj`, or triad root only (e.g., `C`, `Fmaj7`, `Bb6`)
- **Minor:** `m7`, `min7`, `-7`, `m6`, `m`, `min` (e.g., `Dm7`, `Am6`, `Gm`)
- **Dominant:** `7`, `dom7`, `7alt` (e.g., `G7`, `C7alt`)
- **Half-Diminished & Diminished:** `m7b5`, `ø`, `dim7`, `dim` (e.g., `Bm7b5`, `C#dim7`)

## License

This project is licensed under the **MIT License** — Copyright (c) 2026 **Peppe Tundo**.  
You are free to use, modify, and distribute this software, provided that the original copyright notice and permission notice are included.

