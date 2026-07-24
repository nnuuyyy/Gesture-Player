# 🎸 Ultimate Air Chord Suite (Gesture Chord Player)

Aplikasi Python berbasis Computer Vision (**MediaPipe Tasks API**) dan Audio Synthesizer (**Pygame** + **NumPy**) yang mengubah gestur tangan menjadi instrumen musik futuristik berbasis webcam secara *real-time*.

---

## 🌟 6 Fitur Keren & Toggle ON/OFF

| Shortcut Keyboard | Fitur | Deskripsi |
| :---: | :--- | :--- |
| **`w`** | **Whammy Bar / Pitch Bend** | Miringkan tangan di udara untuk membelokkan pitch/nada (*pitch bend modulation*). |
| **`s`** / **`1`**-**`4`** | **Multi-Preset Pedalboard** | Ganti preset efek suara: <br> • **1**: Heavy Metal Distortion <br> • **2**: Clean Guitar <br> • **3**: Cyber Synth <br> • **4**: Jazz Organ |
| **`b`** | **Backing Drum Beat** | Putar *beat drum rhythm* (Kick, Snare, Hi-Hat) di latar belakang. Atur tempo dengan **`+`** / **`-`**. |
| **`r`** | **Chord Looper Engine** | Rekam urutan nada (*Record*) dan putar ulang (*Loop Playback*) sebagai *backing track*. |
| **`p`** | **Laser & Particle FX** | Tampilan 6 senar laser virtual & efek percikan partikel neon bergetar saat nada aktif. |
| **`o`** | **Dynamic Octave Shift** | Geser tangan ke atas layar untuk **Oktaf +1** (High Solo), atau ke bawah untuk **Oktaf -1** (Bass). |

---

## 🖐️ Panduan Kontrol Gestur

- **Layar Kiri (Root Note / Kunci Utama)**:
  - 1 Jari = **C** | 2 Jari = **D** | 3 Jari = **E** | 4 Jari = **F** | 5 Jari = **G** | Kepalan = **A** | Pinch = **B**
- **Layar Kanan (Variasi Chord)**:
  - Kepalan (0 Jari) = **MUTE / SUARA MATI**
  - 1 Jari = **Major** | 2 Jari = **Minor** | 3 Jari = **7th** | 4 Jari = **Maj7** | 5 Jari = **Min7**

---

## 🚀 Cara Menjalankan

```powershell
cd E:\GestureChordPlayer
py main.py
```

### Kontrol Tambahan:
- **`m`** : Toggle Mute / Unmute
- **`f`** : Swap/balik kontrol tangan kiri dan kanan
- **`q`** : Keluar dari aplikasi
