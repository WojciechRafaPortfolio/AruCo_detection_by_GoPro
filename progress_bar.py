import cv2
import numpy as np

class ProgressBar:
    def __init__(self, width=600, height=100, bar_height=40,
                 margin=50, bg_color=(30, 30, 30), bar_color=(0, 255, 0),
                 frame_color=(255, 255, 255), font_color=(200, 200, 200),
                 font_scale=0.9, font_thickness=2):
        self.width = width
        self.height = height
        self.bar_height = bar_height
        self.margin = margin
        self.bg_color = bg_color
        self.bar_color = bar_color
        self.frame_color = frame_color
        self.font_color = font_color
        self.font_scale = font_scale
        self.font_thickness = font_thickness
        self.progress = 0  # 0.0 - 1.0

    def update(self, progress):
        """Ustaw nową wartość postępu (float od 0.0 do 1.0)"""
        self.progress = min(max(progress, 0.0), 1.0)

    def draw(self):
        """Zwraca obrazek OpenCV z narysowanym paskiem postępu"""
        img = np.full((self.height, self.width, 3), self.bg_color, dtype=np.uint8)

        # Wymiary paska
        left = self.margin
        right = self.width - self.margin
        top = (self.height - self.bar_height) // 2
        bottom = top + self.bar_height

        # Ramka
        cv2.rectangle(img, (left, top), (right, bottom), self.frame_color, 2)

        # Wypełnienie
        filled_width = int((right - left) * self.progress)
        cv2.rectangle(img, (left, top), (left + filled_width, bottom), self.bar_color, -1)

        # Tekst
        percent = int(self.progress * 100)
        text = f'{percent}%'
        text_size, _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, self.font_scale, self.font_thickness)
        text_x = (self.width - text_size[0]) // 2
        text_y = top - 10
        cv2.putText(img, text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX,
                    self.font_scale, self.font_color, self.font_thickness)

        return img

    def show(self, window_name='Progress'):
        """Wyświetla pasek w oknie OpenCV"""
        cv2.imshow(window_name, self.draw())
        cv2.waitKey(1)