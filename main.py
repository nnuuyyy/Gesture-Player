import cv2
import numpy as np
import time
import math
from hand_detector import HandDetector
from chord_synth import ChordSynthesizer
from visualizer import VisualizerFX

def calculate_hand_tilt(lm_list):
    """Calculates tilt angle of hand (wrist to middle MCP)."""
    wrist = lm_list[0]
    middle_mcp = lm_list[9]
    dx = middle_mcp[0] - wrist[0]
    dy = middle_mcp[1] - wrist[1]
    angle = math.degrees(math.atan2(-dy, dx)) # Degrees (-180 to 180)
    return angle

def main():
    print("=" * 70)
    print(" 🎸 ULTIMATE AIR CHORD SUITE - 6 FITUR KEREN + TOGGLES 🎸")
    print("=" * 70)
    print("TOGGLE SHORTCUTS:")
    print("  [w] : Whammy Bar / Pitch Bend (ON/OFF)")
    print("  [s] / [1-4] : Switch Sound Presets (Metal/Clean/Synth/Organ)")
    print("  [b] : Drum Beat (ON/OFF) | [+] / [-] : Tempo BPM")
    print("  [r] : Chord Looper (OFF -> REC -> PLAY -> OFF)")
    print("  [p] : Laser Strings & Particle FX (ON/OFF)")
    print("  [o] : Dynamic Octave Shift (ON/OFF)")
    print("  [m] : Mute | [f] : Swap Tangan | [q] : Keluar")
    print("-" * 70)

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Tidak dapat mengakses kamera webcam.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    detector = HandDetector(detection_con=0.6, track_con=0.6)
    synth = ChordSynthesizer(preset='HEAVY_METAL')
    vfx = VisualizerFX()

    # Toggle States
    enable_whammy = True
    enable_particles = True
    enable_octave = True
    is_muted = False
    swap_hands = False

    ROOT_MAP = {1: 'C', 2: 'D', 3: 'E', 4: 'F', 5: 'G', 0: 'A'}
    CHORD_TYPE_MAP = {
        1: ('Major', ''), 2: ('Minor', 'm'), 3: ('7th', '7'),
        4: ('Maj7', 'maj7'), 5: ('Min7', 'm7')
    }

    while True:
        success, img = cap.read()
        if not success:
            print("Gagal membaca frame kamera.")
            break

        img = cv2.flip(img, 1)
        h, w, c = img.shape

        # Process hand tracking
        img, hands = detector.find_hands(img, draw=True)

        left_side_hand = None
        right_side_hand = None

        for hand in hands:
            wrist_x = hand['lm_list'][0][0]
            if wrist_x < w // 2:
                left_side_hand = hand
            else:
                right_side_hand = hand

        key_hand = right_side_hand if swap_hands else left_side_hand
        variation_hand = left_side_hand if swap_hands else right_side_hand

        # 1. Determine Root Note
        current_root = None
        left_status_str = "TIDAK TERDETEKSI"
        octave_shift = 0

        if key_hand:
            count = key_hand['count']
            if key_hand['is_pinch']:
                current_root = 'B'
                left_status_str = "Pinch -> B"
            elif count in ROOT_MAP:
                current_root = ROOT_MAP[count]
                left_status_str = f"{count} Jari -> {current_root}"

            # Dynamic Octave Shift from Y-Position
            if enable_octave:
                wrist_y = key_hand['lm_list'][0][1]
                if wrist_y < h * 0.3:
                    octave_shift = 1
                    left_status_str += " (+1 Oct)"
                elif wrist_y > h * 0.7:
                    octave_shift = -1
                    left_status_str += " (-1 Oct)"

            # Emit visual sparks at fingertips
            for lm in key_hand['lm_list']:
                if enable_particles:
                    vfx.emit_sparks(lm[0], lm[1], (0, 255, 255), count=1)

        # 2. Determine Chord Type
        current_type_name = None
        current_type_suffix = ""
        right_status_str = "TIDAK TERDETEKSI"
        whammy_bend = 0.0

        if variation_hand:
            count = variation_hand['count']
            if count == 0:
                current_type_name = None
                right_status_str = "Kepalan -> MUTE"
            elif count in CHORD_TYPE_MAP:
                current_type_name, current_type_suffix = CHORD_TYPE_MAP[count]
                right_status_str = f"{count} Jari -> {current_type_name}"

            # Whammy Bar / Pitch Bend Modulation from Hand Tilt
            if enable_whammy:
                tilt_angle = calculate_hand_tilt(variation_hand['lm_list'])
                # Map angle (-30 to 30 deg) to semitone bend (-1.5 to +1.5)
                whammy_bend = np.clip((tilt_angle - 90.0) / 30.0, -1.5, 1.5)
                if abs(whammy_bend) > 0.2:
                    right_status_str += f" (Whammy: {whammy_bend:+.1f})"

        # 3. Active Chord Resolution & Playback
        active_chord_str = "MUTE / NONE"
        if current_root and current_type_name and not is_muted:
            chord_code = f"{current_root}{current_type_suffix}"
            active_chord_str = f"{chord_code} ({current_root} {current_type_name})"
            synth.play_chord(current_root, current_type_name, octave_shift, whammy_bend)
        else:
            synth.stop()

        # Update visualizer strings & particles
        vfx.update_and_draw(img, is_active=(active_chord_str != "MUTE / NONE"),
                            active_chord_name=active_chord_str,
                            enable_particles=enable_particles, enable_strings=True)

        # =========================================================================
        # RENDER CYBERPUNK HUD UI DASHBOARD WITH TOGGLE BADGES
        # =========================================================================
        overlay = img.copy()
        cv2.rectangle(overlay, (0, 0), (w, 95), (15, 15, 25), -1)
        cv2.addWeighted(overlay, 0.8, img, 0.2, 0, img)

        # Main Title & Preset Badge
        preset_colors = {
            'HEAVY_METAL': (0, 100, 255),
            'CLEAN_GUITAR': (0, 255, 128),
            'CYBER_SYNTH': (255, 0, 200),
            'JAZZ_ORGAN': (255, 215, 0)
        }
        p_color = preset_colors.get(synth.preset, (255, 255, 255))
        cv2.putText(img, f"AIR CHORD SUITE [{synth.preset}]", (20, 35),
                    cv2.FONT_HERSHEY_DUPLEX, 0.75, p_color, 2)

        # Active Chord Badge
        badge_color = (0, 230, 115) if active_chord_str != "MUTE / NONE" else (80, 80, 100)
        cv2.rectangle(img, (w // 2 - 200, 10), (w // 2 + 200, 55), (35, 35, 50), -1)
        cv2.rectangle(img, (w // 2 - 200, 10), (w // 2 + 200, 55), badge_color, 2)
        cv2.putText(img, f"CHORD: {active_chord_str}", (w // 2 - 180, 42),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)

        # Toggle Badges Row
        badge_y = 70
        badges = [
            (f"WHAMMY [w]: {'ON' if enable_whammy else 'OFF'}", (0, 255, 255) if enable_whammy else (100, 100, 100)),
            (f"BEAT [b]: {'ON' if synth.beat_enabled else 'OFF'} ({synth.bpm}BPM)", (255, 0, 255) if synth.beat_enabled else (100, 100, 100)),
            (f"LOOP [r]: {synth.looper_state}", (0, 255, 0) if synth.looper_state != 'OFF' else (100, 100, 100)),
            (f"OCTAVE [o]: {'ON' if enable_octave else 'OFF'}", (255, 200, 0) if enable_octave else (100, 100, 100)),
            (f"FX [p]: {'ON' if enable_particles else 'OFF'}", (0, 200, 255) if enable_particles else (100, 100, 100))
        ]

        bx = 20
        for text, col in badges:
            cv2.putText(img, text, (bx, badge_y + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.42, col, 1)
            bx += 240

        # Center Divider Line
        cv2.line(img, (w // 2, 100), (w // 2, h - 145), (60, 60, 80), 2)

        # Left/Right Status Panels
        panel_y = 110
        cv2.rectangle(img, (20, panel_y), (340, panel_y + 90), (30, 30, 40), -1)
        cv2.rectangle(img, (20, panel_y), (340, panel_y + 90), (255, 140, 0), 2)
        cv2.putText(img, "[ LAYAR KIRI - NADA DASAR ]", (30, panel_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 140, 0), 2)
        cv2.putText(img, f"Status: {left_status_str}", (30, panel_y + 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        cv2.rectangle(img, (w - 340, panel_y), (w - 20, panel_y + 90), (30, 30, 40), -1)
        cv2.rectangle(img, (w - 340, panel_y), (w - 20, panel_y + 90), (0, 200, 255), 2)
        cv2.putText(img, "[ LAYAR KANAN - VARIASI ]", (w - 325, panel_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 200, 255), 2)
        cv2.putText(img, f"Status: {right_status_str}", (w - 325, panel_y + 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # Bottom Reference Bar
        guide_y = h - 110
        cv2.rectangle(img, (20, guide_y), (w - 20, h - 15), (20, 20, 30), -1)
        cv2.rectangle(img, (20, guide_y), (w - 20, h - 15), (100, 100, 120), 1)

        cv2.putText(img, "SHORTCUT TOGGLE (ON/OFF):", (35, guide_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 215, 0), 2)
        cv2.putText(img, "[w]:Whammy  [b]:Drum  [r]:Looper  [s]/[1-4]:Preset  [p]:Particle  [o]:Octave  [+]/[-]:BPM", (35, guide_y + 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 220, 220), 1)
        cv2.putText(img, "[m]:Mute  [f]:Swap  [q]:Keluar", (w - 250, guide_y + 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (170, 170, 190), 1)

        cv2.imshow("Air Chord Suite", img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('w'): # Whammy Toggle
            enable_whammy = not enable_whammy
            print(f"Whammy Bar: {'ON' if enable_whammy else 'OFF'}")
        elif key == ord('b'): # Drum Beat Toggle
            synth.toggle_drum_beat()
            print(f"Drum Beat: {'ON' if synth.beat_enabled else 'OFF'}")
        elif key == ord('+') or key == ord('='): # Increase BPM
            synth.set_bpm(synth.bpm + 5)
        elif key == ord('-'): # Decrease BPM
            synth.set_bpm(synth.bpm - 5)
        elif key == ord('r'): # Looper Cycle
            st = synth.toggle_looper()
            print(f"Looper State: {st}")
        elif key == ord('s'): # Cycle Preset
            p = synth.cycle_preset()
            print(f"Sound Preset: {p}")
        elif key == ord('1'):
            synth.set_preset('HEAVY_METAL')
        elif key == ord('2'):
            synth.set_preset('CLEAN_GUITAR')
        elif key == ord('3'):
            synth.set_preset('CYBER_SYNTH')
        elif key == ord('4'):
            synth.set_preset('JAZZ_ORGAN')
        elif key == ord('p'): # Particles Toggle
            enable_particles = not enable_particles
        elif key == ord('o'): # Octave Toggle
            enable_octave = not enable_octave
        elif key == ord('m'):
            is_muted = not is_muted
        elif key == ord('f'):
            swap_hands = not swap_hands

    synth.stop()
    cap.release()
    cv2.destroyAllWindows()
    print("Aplikasi Air Chord Suite ditutup.")

if __name__ == "__main__":
    main()
