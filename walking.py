#!/usr/bin/env python3
# MIT License - Copyright (c) 2026 Peppe Tundo
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import argparse
import subprocess
import sys
from bass_engine import generate_walking_bass
from midi_utils import export_to_midi

def ensure_fpdf():
    try:
        import fpdf  # noqa: F401
    except ImportError:
        print("Library 'fpdf2' not found. Installing via pip...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "fpdf2"])

def validate_percent(value: str) -> float:
    try:
        val = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not a valid number.")
    if not (0.0 <= val <= 100.0):
        raise argparse.ArgumentTypeError("The value for --nct must be between 0 and 100.")
    return val

def validate_repeats(value: str) -> int:
    try:
        val = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{value}' is not a valid integer.")
    if val < 1:
        raise argparse.ArgumentTypeError("The number of repeats must be at least 1.")
    return val

def main():
    parser = argparse.ArgumentParser(
        description="Walking Bass line generator with optional MIDI and PDF export."
    )
    parser.add_argument(
        '--chords', 
        type=str, 
        required=True, 
        help='Chord progression separated by | (e.g., "Dm7 | G7 | Cmaj7 | %%")'
    )
    parser.add_argument(
        '--midi', 
        type=str, 
        default=None, 
        help='Output MIDI file path to generate (e.g., walking.mid)'
    )
    parser.add_argument(
        '--pdf', 
        type=str, 
        default=None, 
        help='Output PDF file path to generate (e.g., "My Walking Line.pdf")'
    )
    parser.add_argument(
        '--tab', 
        action='store_true', 
        help='Include 4-string bass tablature under the staff in the PDF output'
    )
    parser.add_argument(
        '--bpm', 
        type=int, 
        default=120, 
        help='Tempo in BPM for the MIDI file (default: 120)'
    )
    parser.add_argument(
        '--nct', 
        type=validate_percent, 
        default=100.0, 
        help='Probability (0-100) of using non-chord tones on odd beats (default: 100)'
    )
    parser.add_argument(
        '--repeats', 
        type=validate_repeats, 
        default=1, 
        help='Number of repetitions (choruses) of the chord progression (default: 1)'
    )
    
    args = parser.parse_args()
    
    text_line, midi_notes = generate_walking_bass(
        args.chords, 
        nct_percent=args.nct, 
        repeats=args.repeats
    )
    print(text_line)
    
    if args.midi:
        export_to_midi(midi_notes, args.midi, bpm=args.bpm)
        print(f"MIDI file successfully saved to: {args.midi} ({args.bpm} BPM, {args.repeats} repeats)")
        
    if args.pdf:
        ensure_fpdf()
        from pdf_utils import export_to_pdf
        export_to_pdf(
            midi_notes, 
            args.chords, 
            args.pdf, 
            repeats=args.repeats, 
            include_tab=args.tab
        )
        tab_msg = " with tablature" if args.tab else ""
        print(f"PDF score{tab_msg} successfully saved to: {args.pdf}")

if __name__ == "__main__":
    main()

