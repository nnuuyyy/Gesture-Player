# 🎵 Air Chord Gesture Player (Detection Jari & Chord Musik)

Aplikasi Python berbasis Computer Vision (**MediaPipe** + **OpenCV**) dan Synthesizer Audio (**Pygame** + **NumPy**) yang dapat mendeteksi gestur & jumlah jari dari webcam secara *real-time* untuk memainkan chord dan nada musik.

---

## 📌 Fitur Utama

- **Deteksi Dua Tangan Secara Real-time**:
  - **Tangan Kiri**: Memilih **Nada Dasar / Root Note** (C, D, E, F, G, A, B).
  - **Tangan Kanan**: Memilih **Kualitas Chord** (Major, Minor, 7th, Maj7, Min7, atau Mute).
- **Audio Synthesizer Polyphonic Hifi**:
  - Suara piano/organ sintetis yang hangat dengan envelope ADSR tanpa kliping/popping.
- **Tampilan Interface (HUD Modern)**:
  - Tampilan rangka tangan (*hand landmarks*) secara visual.
  - Overlay status chord yang aktif, panduan gestur di layar, serta shortcut keyboard.

---

## 🖐️ Panduan Gestur Jari

### 1. Tangan Kiri (Root Note / Kunci Utama)
| Gestur Jari Tangan Kiri | Nada Dasar (Root Note) |
| :--- | :--- |
| **1 Jari** (Telunjuk) | **C** |
| **2 Jari** (Telunjuk + Tengah) | **D** |
| **3 Jari** (Telunjuk + Tengah + Manis) | **E** |
| **4 Jari** (Empat Jari) | **F** |
| **5 Jari** (Semua Jari Terbuka) | **G** |
| **0 Jari / Kepalan** | **A** |
| **Pinch** (Cubit Jempol & Telunjuk) | **B** |

### 2. Tangan Kanan (Kualitas Chord / Variasi)
| Gestur Jari Tangan Kanan | Kualitas Chord | Contoh (dengan Root C) |
| :--- | :--- | :--- |
| **0 Jari / Kepalan** | **MUTE / OFF** (Suara mati) | Suara Terhenti |
| **1 Jari** | **Major** | **C** (C Mayor: C-E-G) |
| **2 Jari** | **Minor** | **Cm** (C Minor: C-D#-G) |
| **3 Jari** | **7th** (Dominant 7) | **C7** (C-E-G-A#) |
| **4 Jari** | **Major 7th** | **Cmaj7** (C-E-G-B) |
| **5 Jari** | **Minor 7th** | **Cm7** (C-D#-G-A#) |

---

## 🚀 Cara Menjalankan

1. Pastikan Anda berada di direktori proyek `E:\GestureChordPlayer`:
   ```bash
   cd E:\GestureChordPlayer
   ```

2. Jalankan script utama:
   ```bash
   py main.py
   ```

3. Kontrol Keyboard:
   - **`q`** : Keluar dari aplikasi.
   - **`m`** : Toggle Mute (Matikan/Nyalakan Suara).

---

## 🛠️ Dependensi
- `opencv-python`
- `mediapipe`
- `pygame`
- `numpy`
- `sounddevice`
