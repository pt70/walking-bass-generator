# Walking Bass Generator

A Python CLI tool that generates realistic jazz walking bass lines from chord progressions, outputting readable note names (with octaves), playable Standard MIDI Files (`.mid`), and engraved 4/4 bass-clef sheet music (`.pdf`) with optional 4-string tablature.

## Features

- **Musically Aware Generation:** Applies standard jazz walking bass conventions:
  - Roots and chord inversions on strong beats (Beats 1 and 3).
  - Stepwise scalar motion, arpeggiated lines, dominant leaps, enclosures, and chromatic approaches on Beat 4.
  - Harmonic validation for descending chromatic approaches (allowed only when functional to the current harmony, such as the `b9` on dominant chords).
  - Smooth register transitions and melodic wave motion on static/modal vamps (e.g., *So What* style).
- **Standard MIDI File Export (`--midi`):** Pure-Python SMF Format 0 writer using Acoustic Bass (GM Patch #32), centered panning, and swing-accented dynamics.
- **PDF Sheet Music & Tablature (`--pdf`, `--tab`):** Generates A4 sheet music in 4/4 bass clef with chord symbols (using `%` for repeated bars), engraved flat accidentals, and optional 4-string bass tablature (`E-A-D-G`).
- **Customizable Feel & Complexity:** Control the probability of non-chord tones on odd beats (`--nct`), tempo (`--bpm`), and chorus repetitions (`--repeats`).

## Project Structure

```text
.
├── walking.py       # CLI entry point and argument parser
├── bass_engine.py   # Walking bass line generation logic
├── harmony.py       # Chord definitions, note mapping, and progression parser
├── midi_utils.py    # Pure-Python Standard MIDI File (SMF) writer
├── pdf_utils.py     # PDF bass-clef score and tablature renderer
├── LICENSE          # MIT License
└── README.md
```

## Requirements

- **Python 3.7+**
- **Zero external dependencies** for CLI text and MIDI generation.
- **`fpdf2`** is used only when `--pdf` is invoked and is **automatically installed via `pip`** if not already present on your system.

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
Generate a `.mid` file at 130 BPM:
```bash
./walking.py --chords "Dm7 | G7 | Cmaj7 | %" --midi ii_v_i.mid --bpm 130
```

### Export to PDF Score & Tablature
Generate a PDF sheet music file titled `"Autumn Leaves"` with 4-string bass tablature included:
```bash
./walking.py --chords "Cm7 | F7 | Bbmaj7 | Ebmaj7" --pdf "Autumn Leaves.pdf" --tab
```

### Multi-Chorus & Modal Vamps
Generate 2 choruses of an 8-bar modal vamp with 50% non-chord tone probability on odd beats, exporting both MIDI and PDF:
```bash
./walking.py --chords "Dm7 | % | % | % | % | % | % | %" --nct 50 --repeats 2 --bpm 140 --midi sowhat.mid --pdf "So What Bass.pdf" --tab
```

## CLI Options

| Option | Required | Default | Description |
| :--- | :---: | :---: | :--- |
| `--chords` | Yes | — | Chord progression separated by `\|` (use `%` to repeat the previous chord). |
| `--midi` | No | `None` | Output filename to export a Standard MIDI File (e.g., `output.mid`). |
| `--pdf` | No | `None` | Output filename to export a 4/4 bass-clef PDF score (the filename without extension is used as the score title). |
| `--tab` | No | `False` | Include 4-string bass tablature under the staff when `--pdf` is enabled. |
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

