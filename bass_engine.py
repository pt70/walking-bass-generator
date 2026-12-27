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

import random
from harmony import MIN_MIDI, MAX_MIDI, midi_to_name, parse_progression

def get_candidates_in_range(pitch_classes: list, reference_midi: int, max_dist: int = 8) -> list:
    candidates = []
    for midi in range(MIN_MIDI, MAX_MIDI + 1):
        if (midi % 12) in pitch_classes and abs(midi - reference_midi) <= max_dist:
            candidates.append(midi)
    return candidates

def pick_weighted_closest(candidates: list, target_midi: int, exclude: int = None, avoid_same: bool = False) -> int:
    valid = [c for c in candidates if c != exclude]
    if not valid:
        valid = candidates if candidates else [target_midi]
    
    weights = []
    for c in valid:
        dist = abs(c - target_midi)
        if avoid_same and dist == 0:
            weights.append(0.05)
        else:
            # Tight distance weighting to ensure smooth stepwise transitions
            weights.append(1.0 / ((dist ** 1.5) + 1.0))
            
    return random.choices(valid, weights=weights, k=1)[0]

def generate_walking_bass(progression_str: str, nct_percent: float = 100.0, repeats: int = 1) -> tuple:
    measures = parse_progression(progression_str, repeats=repeats)
    num_measures = len(measures)
    
    nct_factor = max(0.0, min(100.0, nct_percent)) / 100.0
    non_root_b1_prob = 0.15 * nct_factor
    non_chord_b3_prob = 0.25 * nct_factor
    enclosure_weight = 0.10 * nct_factor
    
    beat1_notes = []
    current_midi = 38  # D2
    wave_dir = 1
    static_streak = 0
    
    for i, chord in enumerate(measures):
        is_same_chord = (i > 0 and chord['name'] == measures[i - 1]['name'])
        static_streak = (static_streak + 1) if is_same_chord else 0
        
        if current_midi >= 49:
            wave_dir = -1
        elif current_midi <= 34:
            wave_dir = 1
        elif static_streak > 0 and random.random() < 0.15:
            wave_dir *= -1

        effective_non_root_prob = min(0.75, non_root_b1_prob + (0.15 * min(static_streak, 4)))
        
        if i == 0 or random.random() >= effective_non_root_prob:
            target_pcs = [chord['root']]
        else:
            target_pcs = chord['chord_tones'][1:]
            
        if is_same_chord:
            # Gradual shift of a third or fourth (3-5 semitones) along the melodic wave
            shift = wave_dir * random.randint(3, 5)
            ideal_target = max(MIN_MIDI + 2, min(MAX_MIDI - 2, current_midi + shift))
            candidates = get_candidates_in_range(target_pcs, ideal_target, max_dist=7)
            if not candidates:
                candidates = get_candidates_in_range(chord['chord_tones'], ideal_target, max_dist=7)
            chosen = pick_weighted_closest(candidates, ideal_target, avoid_same=True)
        else:
            candidates = get_candidates_in_range(target_pcs, current_midi, max_dist=8)
            chosen = pick_weighted_closest(candidates, current_midi)
            
        beat1_notes.append(chosen)
        current_midi = chosen

    output_measures = []
    all_midi_notes = []
    
    for i, chord in enumerate(measures):
        b1 = beat1_notes[i]
        next_b1 = beat1_notes[i + 1] if i + 1 < num_measures else beat1_notes[0]
        is_same_chord = (i + 1 < num_measures and chord['name'] == measures[i + 1]['name'])
        
        above_pc = (next_b1 + 1) % 12
        is_dominant = (
            any(tag in chord['name'] for tag in ('7', 'alt'))
            and 'maj7' not in chord['name']
            and 'm7' not in chord['name']
        )
        is_b9_of_dom = is_dominant and (above_pc == (chord['root'] + 1) % 12)
        
        desc_chromatic_valid = (
            above_pc in chord['scale_tones']
            or above_pc in chord['chord_tones']
            or is_b9_of_dom
        )
        
        dom_weight = 0.05 if is_same_chord else 0.20
        diat_weight = 0.45 if is_same_chord else 0.30
        
        approach_type = random.choices(
            ['chromatic', 'diatonic', 'dominant', 'enclosure'],
            weights=[0.40, diat_weight, dom_weight, enclosure_weight],
            k=1
        )[0]
        
        b4 = None
        if approach_type == 'chromatic':
            valid_steps = [-1, 1] if desc_chromatic_valid else [-1]
            step = random.choice(valid_steps)
            b4 = next_b1 + step
        elif approach_type == 'diatonic':
            scale_cands = get_candidates_in_range(chord['scale_tones'], next_b1, max_dist=3)
            scale_cands = [c for c in scale_cands if c != next_b1]
            b4 = random.choice(scale_cands) if scale_cands else next_b1 - 1
        elif approach_type == 'dominant':
            # Pick the dominant (5th above or 4th below) closest to the middle register
            mid_reg = (b1 + next_b1) // 2
            dom_cands = [next_b1 + 7, next_b1 - 5]
            valid_dom = [c for c in dom_cands if MIN_MIDI <= c <= MAX_MIDI]
            b4 = min(valid_dom, key=lambda x: abs(x - mid_reg)) if valid_dom else next_b1 - 1
        elif approach_type == 'enclosure':
            direction = random.choice([1, -1]) if desc_chromatic_valid else 1
            b3 = next_b1 + (direction * random.choice([1, 2]))
            b4 = next_b1 - direction

        if not (MIN_MIDI <= b4 <= MAX_MIDI):
            b4 = next_b1 - 1 if next_b1 > MIN_MIDI else next_b1 + 1

        # BEAT 3 (2/3 of the path between b1 and next_b1 for gradual ascent/descent)
        if approach_type != 'enclosure':
            use_scale_on_b3 = random.random() < non_chord_b3_prob
            pool = chord['scale_tones'] if use_scale_on_b3 else chord['chord_tones']
            if b1 == next_b1:
                arch_dir = 1 if b1 < 44 else -1
                target_b3 = b1 + (arch_dir * random.choice([4, 5]))
            else:
                target_b3 = round(b1 + (next_b1 - b1) * 0.66)
            cands_b3 = get_candidates_in_range(pool, target_b3, max_dist=5)
            b3 = pick_weighted_closest(cands_b3, target_b3, exclude=b4, avoid_same=True)

        # BEAT 2 (1/3 of the path between b1 and next_b1)
        diff_1_3 = b3 - b1
        if abs(diff_1_3) == 2:
            b2 = b1 + (1 if diff_1_3 > 0 else -1)
        elif abs(diff_1_3) in (3, 4):
            mid = (b1 + b3) // 2
            cands_b2 = get_candidates_in_range(chord['scale_tones'], mid, max_dist=3)
            b2 = pick_weighted_closest(cands_b2, mid, exclude=b1)
        else:
            target_b2 = round(b1 + (b3 - b1) * 0.5)
            pool_b2 = chord['scale_tones'] if random.random() < 0.70 else chord['chord_tones']
            cands_b2 = get_candidates_in_range(pool_b2, target_b2, max_dist=4)
            b2 = pick_weighted_closest(cands_b2, target_b2, exclude=b1)

        measure_midi = (b1, b2, b3, b4)
        all_midi_notes.extend(measure_midi)
        
        measure_notes = [midi_to_name(n) for n in measure_midi]
        output_measures.append(" ".join(measure_notes))
    return " | ".join(output_measures), all_midi_notes

