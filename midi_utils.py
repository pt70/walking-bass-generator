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

import struct

def encode_vlq(value: int) -> bytes:
    if value == 0:
        return b'\x00'
    chunks = []
    while value > 0:
        chunks.append(value & 0x7F)
        value >>= 7
    chunks.reverse()
    out = bytearray()
    for i, c in enumerate(chunks):
        if i < len(chunks) - 1:
            out.append(c | 0x80)
        else:
            out.append(c)
    return bytes(out)

def export_to_midi(midi_notes: list, filename: str, bpm: int = 120):
    ticks_per_beat = 480
    note_duration = int(ticks_per_beat * 0.92)
    rest_duration = ticks_per_beat - note_duration
    
    track_events = bytearray()
    
    tempo_us = int(60_000_000 / bpm)
    track_events += b'\x00\xFF\x51\x03' + tempo_us.to_bytes(3, 'big')
    track_events += b'\x00\xFF\x58\x04\x04\x02\x18\x08'
    track_events += b'\x00\xC0\x20'
    track_events += b'\x00\xB0\x0A\x40'
    track_events += b'\x00\xB0\x07\x64'
    
    for i, note in enumerate(midi_notes):
        velocity = 95 if (i % 4) in (1, 3) else 85
        delta_on = 0 if i == 0 else rest_duration
        track_events += encode_vlq(delta_on) + bytes([0x90, note, velocity])
        track_events += encode_vlq(note_duration) + bytes([0x80, note, 0])
        
    track_events += b'\x00\xFF\x2F\x00'
    
    header = b'MThd' + struct.pack('>IHHH', 6, 0, 1, ticks_per_beat)
    track = b'MTrk' + struct.pack('>I', len(track_events)) + bytes(track_events)
    
    with open(filename, 'wb') as f:
        f.write(header + track)
