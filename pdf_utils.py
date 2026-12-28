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

import os
from fpdf import FPDF
from harmony import parse_progression

PC_TO_DIATONIC = [
    (0, False), (1, True), (1, False), (2, True), (2, False), (3, False),
    (4, True), (4, False), (5, True), (5, False), (6, True), (6, False)
]

# Standard 4-string bass open MIDI notes: G2=43, D2=38, A1=33, E1=28
BASS_STRINGS = [43, 38, 33, 28]

def midi_to_bass_clef_pos(midi_num: int) -> tuple:
    """Returns (staff_step_from_G1, is_flat). G1 (MIDI 31) is bottom line (step 0)."""
    octave = (midi_num // 12) - 1
    deg, is_flat = PC_TO_DIATONIC[midi_num % 12]
    return (octave * 7 + deg) - 11, is_flat

def midi_to_tab(midi_num: int) -> tuple:
    """Returns (string_idx 0..3 from G to E, fret_number) preferring low positions."""
    for s_idx, open_midi in enumerate(BASS_STRINGS):
        if 0 <= midi_num - open_midi <= 15:
            return s_idx, midi_num - open_midi
    return 3, max(0, midi_num - 28)

def _draw_bass_clef(pdf: FPDF, x: float, top_y: float, sp: float):
    """Draws a stylized bass clef anchored on the F2 line (2nd line from top)."""
    f2_y = top_y + sp
    pdf.set_fill_color(0, 0, 0)
    pdf.set_draw_color(0, 0, 0)
    pdf.ellipse(x + 1.0, f2_y - 0.8, 1.6, 1.6, style="F")
    pdf.set_line_width(0.55)
    pts = [
        (x + 1.8, f2_y),
        (x + 2.4, top_y + 0.2 * sp),
        (x + 4.2, top_y + 0.1 * sp),
        (x + 5.1, f2_y),
        (x + 4.6, top_y + 2.3 * sp),
        (x + 2.8, top_y + 3.4 * sp),
        (x + 1.0, top_y + 3.9 * sp),
    ]
    for i in range(len(pts) - 1):
        pdf.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
    pdf.ellipse(x + 5.8, f2_y - 1.1, 0.9, 0.9, style="F")
    pdf.ellipse(x + 5.8, f2_y + 0.3, 0.9, 0.9, style="F")

def _draw_flat(pdf: FPDF, x: float, ny: float, sp: float):
    """Draws a proper engraved musical flat symbol with tall stem and asymmetric belly."""
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.28)
    stem_top = ny - 2.15 * sp
    stem_bot = ny + 0.55 * sp
    pdf.line(x, stem_top, x, stem_bot)
    belly_pts = [
        (x, ny - 0.35 * sp),
        (x + 0.55 * sp, ny - 0.72 * sp),
        (x + 0.92 * sp, ny - 0.38 * sp),
        (x + 0.78 * sp, ny + 0.12 * sp),
        (x + 0.32 * sp, ny + 0.42 * sp),
        (x, stem_bot),
    ]
    for i in range(len(belly_pts) - 1):
        pdf.line(belly_pts[i][0], belly_pts[i][1], belly_pts[i + 1][0], belly_pts[i + 1][1])

def export_to_pdf(midi_notes: list, chords_str: str, filename: str, repeats: int = 1, include_tab: bool = False):
    title = os.path.splitext(os.path.basename(filename))[0]
    measures = parse_progression(chords_str, repeats=repeats)
    num_measures = len(measures)

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()

    margin_x = 15.0
    usable_w = 210.0 - 2 * margin_x
    sp = 2.2
    tab_sp = 3.0
    sys_h = 44.0 if include_tab else 32.0

    # Title and subtitle
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(margin_x, 14.0)
    pdf.cell(0, 8, title)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_xy(margin_x, 14.0)
    pdf.cell(usable_w, 8, "Walking Bass - 4/4", align="R")

    y_cursor = 38.0

    for sys_start in range(0, num_measures, 4):
        if y_cursor + sys_h > 282.0:
            pdf.add_page()
            y_cursor = 24.0

        top_y = y_cursor
        bottom_y = top_y + 4 * sp

        # Draw 5 staff lines
        pdf.set_draw_color(0, 0, 0)
        pdf.set_line_width(0.22)
        for i in range(5):
            ly = top_y + i * sp
            pdf.line(margin_x, ly, margin_x + usable_w, ly)

        # Draw 4 TAB lines if requested
        tab_top_y = bottom_y + 7.5
        if include_tab:
            pdf.set_draw_color(100, 100, 100)
            pdf.set_line_width(0.18)
            for i in range(4):
                ty = tab_top_y + i * tab_sp
                pdf.line(margin_x, ty, margin_x + usable_w, ty)
            pdf.set_font("Helvetica", "B", 7)
            for idx, ch in enumerate(("T", "A", "B")):
                pdf.text(margin_x + 1.2, tab_top_y + 2.3 + idx * 3.0, ch)

        lowest_y = (tab_top_y + 3 * tab_sp) if include_tab else bottom_y
        pdf.set_draw_color(0, 0, 0)
        pdf.set_line_width(0.35)
        pdf.line(margin_x, top_y, margin_x, lowest_y)

        _draw_bass_clef(pdf, margin_x + 1.5, top_y, sp)

        header_w = 10.5
        if sys_start == 0:
            pdf.set_font("Helvetica", "B", 12)
            pdf.text(margin_x + 10.0, top_y + 1.85 * sp, "4")
            pdf.text(margin_x + 10.0, top_y + 3.85 * sp, "4")
            header_w = 15.0

        meas_w = (usable_w - header_w) / 4.0
        sys_measures = min(4, num_measures - sys_start)

        for m_off in range(sys_measures):
            m_idx = sys_start + m_off
            mx_start = margin_x + header_w + m_off * meas_w
            mx_end = mx_start + meas_w
            beat_w = meas_w / 4.0

            # End barline (double bar on final measure)
            if m_idx == num_measures - 1:
                pdf.set_line_width(0.25)
                pdf.line(mx_end - 1.1, top_y, mx_end - 1.1, lowest_y)
                pdf.set_line_width(0.65)
                pdf.line(mx_end, top_y, mx_end, lowest_y)
            else:
                pdf.set_line_width(0.25)
                pdf.line(mx_end, top_y, mx_end, lowest_y)

            highest_y = top_y

            for b in range(4):
                note_midi = midi_notes[m_idx * 4 + b]
                nx = mx_start + (b + 0.5) * beat_w
                step, is_flat = midi_to_bass_clef_pos(note_midi)
                ny = bottom_y - step * (sp / 2.0)

                # Ledger lines
                pdf.set_line_width(0.22)
                if step <= -2:
                    for ls in range(-2, step - 1, -2):
                        ly = bottom_y - ls * (sp / 2.0)
                        pdf.line(nx - 2.1, ly, nx + 2.1, ly)
                elif step >= 10:
                    for ls in range(10, step + 1, 2):
                        ly = bottom_y - ls * (sp / 2.0)
                        pdf.line(nx - 2.1, ly, nx + 2.1, ly)

                # Flat accidental
                if is_flat:
                    _draw_flat(pdf, nx - 4.2, ny, sp)

                # Notehead and stem
                pdf.set_fill_color(0, 0, 0)
                pdf.ellipse(nx - 1.25, ny - 0.9, 2.5, 1.8, style="F")
                pdf.set_line_width(0.26)
                if step < 4:
                    stem_top = ny - 3.2 * sp
                    pdf.line(nx + 1.15, ny, nx + 1.15, stem_top)
                    highest_y = min(highest_y, stem_top)
                else:
                    pdf.line(nx - 1.15, ny, nx - 1.15, ny + 3.2 * sp)
                    highest_y = min(highest_y, ny - 1.2)

                # Tablature fret number
                if include_tab:
                    s_idx, fret = midi_to_tab(note_midi)
                    ty = tab_top_y + s_idx * tab_sp
                    fret_str = str(fret)
                    bw = 2.6 if len(fret_str) == 1 else 3.8
                    pdf.set_fill_color(255, 255, 255)
                    pdf.rect(nx - bw / 2, ty - 1.2, bw, 2.4, style="F")
                    pdf.set_font("Helvetica", "B", 7.5)
                    pdf.text(nx - bw / 2 + 0.5, ty + 0.9, fret_str)

            # Chord symbol or '%' aligned above the first note of the measure
            is_repeated = (m_idx > 0 and measures[m_idx]['name'] == measures[m_idx - 1]['name'])
            chord_label = "%" if is_repeated else measures[m_idx]['name']
            chord_x = mx_start + 0.5 * beat_w - 1.5
            chord_y = min(top_y - 4.5, highest_y - 2.5)

            pdf.set_font("Helvetica", "B", 10)
            pdf.text(chord_x, chord_y, chord_label)

        y_cursor += sys_h

    pdf.output(filename)

