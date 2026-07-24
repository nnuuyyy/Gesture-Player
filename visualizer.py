import cv2
import numpy as np
import random
import math

class Particle:
    """Represents a glowing neon spark particle for visual feedback."""
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2.0, 7.0)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.size = random.randint(3, 7)
        self.color = color
        self.alpha = 1.0
        self.decay = random.uniform(0.04, 0.08)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.alpha -= self.decay
        self.size = max(1, int(self.size * 0.95))
        return self.alpha > 0

    def draw(self, img):
        if self.alpha <= 0:
            return
        px, py = int(self.x), int(self.y)
        h, w, _ = img.shape
        if 0 <= px < w and 0 <= py < h:
            color_with_alpha = [int(c * self.alpha) for c in self.color]
            cv2.circle(img, (px, py), self.size, color_with_alpha, -1, cv2.LINE_AA)

class VisualizerFX:
    """
    Renders 6 vibrating neon laser guitar strings and particle spark effects.
    """
    STRING_COLORS = [
        (0, 255, 255),  # E (Yellow/Cyan)
        (255, 0, 255),  # A (Magenta)
        (0, 200, 255),  # D (Orange)
        (255, 255, 0),  # G (Cyan)
        (0, 255, 128),  # B (Green)
        (255, 100, 100) # e (Blue)
    ]

    def __init__(self):
        self.particles = []
        self.vibration_phase = 0.0

    def emit_sparks(self, x, y, color=(0, 255, 255), count=10):
        """Emits particle sparks at coordinate (x, y)."""
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def update_and_draw(self, img, is_active=True, active_chord_name="NONE", enable_particles=True, enable_strings=True):
        """Updates and draws laser strings and particles onto the image frame."""
        h, w, _ = img.shape
        self.vibration_phase += 0.4

        # 1. Draw 6 Virtual Laser Strings
        if enable_strings:
            string_spacing = 35
            start_y = h // 2 - 100

            for i in range(6):
                sy = start_y + i * string_spacing
                color = self.STRING_COLORS[i]

                # Draw vibrating sine wave if chord is active
                if is_active and active_chord_name != "MUTE / NONE":
                    amplitude = random.uniform(3.0, 8.0)
                    pts = []
                    for x in range(30, w - 30, 10):
                        vy = int(sy + amplitude * math.sin(0.05 * x + self.vibration_phase + i))
                        pts.append((x, vy))

                    for j in range(len(pts) - 1):
                        cv2.line(img, pts[j], pts[j+1], color, 2, cv2.LINE_AA)
                else:
                    # Static straight laser string
                    cv2.line(img, (30, sy), (w - 30, sy), (80, 80, 100), 1, cv2.LINE_AA)

        # 2. Update and Draw Active Particles
        if enable_particles:
            self.particles = [p for p in self.particles if p.update()]
            for p in self.particles:
                p.draw(img)
