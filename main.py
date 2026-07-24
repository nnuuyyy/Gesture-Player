import cv2
import numpy as np
import time
from hand_detector import HandDetector
from chord_synth import ChordSynthesizer

def main():
    print("=" * 60)
    print(" 🎸 AIR CHORD PLAYER - DISTORSI GITAR & HAND DETECTION 🎸")
    print("=" * 60)
    print("Sisi Kiri Layar : Root Note (1=C, 2=D, 3=E, 4=F, 5=G, Kepalan=A, Pinch=B)")
    print("Sisi Kanan Layar: Chord Type (0=Mute, 1=Mayor, 2=Minor, 3=7th, 4=Maj7, 5=Min7)")
    print("Tekan 's' untuk ganti efek suara (Gitar Distorsi / Piano Synth).")
    print("Tekan 'q' pada jendela video untuk keluar.")
    print("-" * 60)

    # Initialize video capture
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("ERROR: Tidak dapat mengakses kamera webcam.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    detector = HandDetector(detection_con=0.6, track_con=0.6)
    synth = ChordSynthesizer(mode='GUITAR')

    # Note & Chord mappings
    ROOT_MAP = {
        1: 'C',
        2: 'D',
        3: 'E',
        4: 'F',
        5: 'G',
        0: 'A'
    }

    CHORD_TYPE_MAP = {
        1: ('Major', ''),
        2: ('Minor', 'm'),
        3: ('7th', '7'),
        4: ('Maj7', 'maj7'),
        5: ('Min7', 'm7')
    }

    is_muted = False
    swap_hands = False # Option to swap left & right hand mapping

    while True:
        success, img = cap.read()
        if not success:
            print("Gagal membaca frame kamera.")
            break

        # Mirror image horizontally for natural selfie perspective
        img = cv2.flip(img, 1)
        h, w, c = img.shape

        # Process hand landmarks
        img, hands = detector.find_hands(img, draw=True)

        left_side_hand = None
        right_side_hand = None

        # Categorize hands based on physical screen position (Wrist X coordinate)
        for hand in hands:
            wrist_x = hand['lm_list'][0][0]
            if wrist_x < w // 2:
                left_side_hand = hand
            else:
                right_side_hand = hand

        # Apply hand swapping if toggled
        key_hand = right_side_hand if swap_hands else left_side_hand
        variation_hand = left_side_hand if swap_hands else right_side_hand

        # Determine Root Note from Key Hand (Left Side of Screen)
        current_root = None
        left_status_str = "TIDAK TERDETEKSI"
        
        if key_hand:
            count = key_hand['count']
            if key_hand['is_pinch']:
                current_root = 'B'
                left_status_str = "Pinch -> B"
            elif count in ROOT_MAP:
                current_root = ROOT_MAP[count]
                left_status_str = f"{count} Jari -> {current_root}"

        # Determine Chord Type from Variation Hand (Right Side of Screen)
        current_type_name = None
        current_type_suffix = ""
        right_status_str = "TIDAK TERDETEKSI"

        if variation_hand:
            count = variation_hand['count']
            if count == 0:
                current_type_name = None
                right_status_str = "Kepalan -> MUTE"
            elif count in CHORD_TYPE_MAP:
                current_type_name, current_type_suffix = CHORD_TYPE_MAP[count]
                right_status_str = f"{count} Jari -> {current_type_name}"

        # Combine into active chord
        active_chord_str = "MUTE / NONE"
        if current_root and current_type_name and not is_muted:
            chord_code = f"{current_root}{current_type_suffix}"
            active_chord_str = f"{chord_code} ({current_root} {current_type_name})"
            synth.play_chord(current_root, current_type_name)
        else:
            synth.stop()

        # =========================================================================
        # RENDER MODERN HUD UI OVERLAY
        # =========================================================================
        overlay = img.copy()

        # Top Header Bar
        cv2.rectangle(overlay, (0, 0), (w, 80), (20, 20, 30), -1)
        cv2.addWeighted(overlay, 0.75, img, 0.25, 0, img)

        mode_icon = "🎸" if synth.mode == 'GUITAR' else "🎹"
        mode_title = "HEAVY GUITAR DISTORTION" if synth.mode == 'GUITAR' else "PIANO SYNTH"
        cv2.putText(img, f"AIR CHORD ({mode_title})", (30, 45),
                    cv2.FONT_HERSHEY_DUPLEX, 0.85, (255, 215, 0), 2)

        # Center Divider Line
        cv2.line(img, (w // 2, 85), (w // 2, h - 145), (60, 60, 80), 2)

        # Active Chord Display (Center Header Badge)
        badge_color = (0, 230, 115) if active_chord_str != "MUTE / NONE" else (80, 80, 100)
        cv2.rectangle(img, (w // 2 - 220, 15), (w // 2 + 220, 65), (35, 35, 50), -1)
        cv2.rectangle(img, (w // 2 - 220, 15), (w // 2 + 220, 65), badge_color, 2)
        cv2.putText(img, f"CHORD: {active_chord_str}", (w // 2 - 200, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 255), 2)

        # Left Screen Panel (Key Selector)
        panel_y = 100
        cv2.rectangle(img, (20, panel_y), (360, panel_y + 110), (30, 30, 40), -1)
        cv2.rectangle(img, (20, panel_y), (360, panel_y + 110), (255, 140, 0), 2)
        cv2.putText(img, "[ LAYAR KIRI - NADA DASAR ]", (35, panel_y + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 140, 0), 2)
        cv2.putText(img, f"Status: {left_status_str}", (35, panel_y + 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Right Screen Panel (Chord Selector)
        cv2.rectangle(img, (w - 360, panel_y), (w - 20, panel_y + 110), (30, 30, 40), -1)
        cv2.rectangle(img, (w - 360, panel_y), (w - 20, panel_y + 110), (0, 200, 255), 2)
        cv2.putText(img, "[ LAYAR KANAN - VARIASI ]", (w - 345, panel_y + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 255), 2)
        cv2.putText(img, f"Status: {right_status_str}", (w - 345, panel_y + 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Bottom Reference Quick Guide Dashboard
        guide_y = h - 140
        cv2.rectangle(img, (20, guide_y), (w - 20, h - 20), (20, 20, 30), -1)
        cv2.rectangle(img, (20, guide_y), (w - 20, h - 20), (100, 100, 120), 1)

        cv2.putText(img, f"EFEK SUARA: {mode_title} (Tekan 's' ganti ke {'PIANO' if synth.mode == 'GUITAR' else 'GUITAR'})", (35, guide_y + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 215, 0), 2)
        
        cv2.putText(img, "KIRI (Key): 1=C  2=D  3=E  4=F  5=G  0=A  Pinch=B", (35, guide_y + 65),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (220, 220, 220), 1)
        
        cv2.putText(img, "KANAN (Chord): 0=Mute  1=Major  2=Minor  3=7th  4=Maj7  5=Min7", (35, guide_y + 95),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (220, 220, 220), 1)

        cv2.putText(img, "Tekan 'q': Keluar | 's': Efek | 'm': Mute | 'f': Swap Tangan", (w - 480, guide_y + 95),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.48, (170, 170, 190), 1)

        cv2.imshow("Air Chord Gesture Player", img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'): # Toggle sound effect (GUITAR / PIANO)
            new_mode = 'PIANO' if synth.mode == 'GUITAR' else 'GUITAR'
            synth.set_sound_mode(new_mode)
            print(f"Mode suara diubah ke: {new_mode}")
        elif key == ord('m'): # Mute toggle
            is_muted = not is_muted
        elif key == ord('f'): # Flip / swap hands
            swap_hands = not swap_hands

    # Cleanup
    synth.stop()
    cap.release()
    cv2.destroyAllWindows()
    print("Aplikasi Air Chord ditutup.")

if __name__ == "__main__":
    main()
