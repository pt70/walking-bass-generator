# MIT License
#
# Copyright (c) 2026 Peppe Tundo
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import re

NOTE_TO_MIDI = {
    'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3,
    'E': 4, 'Fb': 4, 'E#': 5, 'F': 5, 'F#': 6, 'Gb': 6,
    'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10,
    'B': 11, 'Cb': 11, 'B#': 0
}

MIDI_TO_NOTE = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']

CHORD_DEFINITIONS = {
    'maj7':  {'chord': (0, 4, 7, 11), 'scale': (0, 2, 4, 5, 7, 9, 11)},
    'maj6':  {'chord': (0, 4, 7, 9),  'scale': (0, 2, 4, 5, 7, 9, 11)},
    '6':     {'chord': (0, 4, 7, 9),  'scale': (0, 2, 4, 5, 7, 9, 11)},
    'maj':   {'chord': (0, 4, 7),     'scale': (0, 2, 4, 5, 7, 9, 11)},
    '':      {'chord': (0, 4, 7),     'scale': (0, 2, 4, 5, 7, 9, 11)},
    'm7':    {'chord': (0, 3, 7, 10), 'scale': (0, 2, 3, 5, 7, 9, 10)},
    'min7':  {'chord': (0, 3, 7, 10), 'scale': (0, 2, 3, 5, 7, 9, 10)},
    '-7':    {'chord': (0, 3, 7, 10), 'scale': (0, 2, 3, 5, 7, 9, 10)},
    'm6':    {'chord': (0, 3, 7, 9),  'scale': (0, 2, 3, 5, 7, 9, 11)},
    'm':     {'chord': (0, 3, 7),     'scale': (0, 2, 3, 5, 7, 9, 10)},
    'min':   {'chord': (0, 3, 7),     'scale': (0, 2, 3, 5, 7, 9, 10)},
    '7':     {'chord': (0, 4, 7, 10), 'scale': (0, 2, 4, 5, 7, 9, 10)},
    'dom7':  {'chord': (0, 4, 7, 10), 'scale': (0, 2, 4, 5, 7, 9, 10)},
    '7alt':  {'chord': (0, 4, 6, 10), 'scale': (0, 1, 3, 4, 6, 8, 10)},
    'm7b5':  {'chord': (0, 3, 6, 10), 'scale': (0, 1, 3, 5, 6, 8, 10)},
    'ø':     {'chord': (0, 3, 6, 10), 'scale': (0, 1, 3, 5, 6, 8, 10)},
    'dim7':  {'chord': (0, 3, 6, 9),  'scale': (0, 2, 3, 5, 6, 8, 9, 11)},
    'dim':   {'chord': (0, 3, 6),     'scale': (0, 2, 3, 5, 6, 8, 9, 11)},
}

MIN_MIDI = 28  # E1
MAX_MIDI = 55  # G3

def midi_to_name(midi_num: int) -> str:
    octave = (midi_num // 12) - 1
    note_name = MIDI_TO_NOTE[midi_num % 12]
    return f"{note_name}{octave}"

def parse_chord(chord_str: str) -> dict:
    chord_str = chord_str.strip()
    match = re.match(r'^([A-G][b#]?)(.*)$', chord_str)
    if not match:
        raise ValueError(f"Unrecognized chord: '{chord_str}'")
    
    root_str, quality = match.groups()
    root_pc = NOTE_TO_MIDI[root_str]
    
    if quality not in CHORD_DEFINITIONS:
        if 'm' in quality and 'maj' not in quality:
            quality = 'm7'
        elif '7' in quality:
            quality = '7'
        else:
            quality = 'maj7'
            
    return {
        'name': chord_str,
        'root': root_pc,
        'chord_tones': [(root_pc + i) % 12 for i in CHORD_DEFINITIONS[quality]['chord']],
        'scale_tones': [(root_pc + i) % 12 for i in CHORD_DEFINITIONS[quality]['scale']]
    }

def parse_progression(prog_str: str, repeats: int = 1) -> list:
    raw_measures = [m.strip() for m in prog_str.split('|') if m.strip()]
    single_chorus = []
    
    for m in raw_measures:
        if m == '%':
            if not single_chorus:
                raise ValueError("Chord progression cannot start with '%'")
            single_chorus.append(single_chorus[-1])
        else:
            single_chorus.append(parse_chord(m))
            
    return single_chorus * repeats

