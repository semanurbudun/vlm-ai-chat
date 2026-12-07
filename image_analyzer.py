# Semanur Büdün - 28.09.2026

import logging

from ultralytics import YOLO


class ImageAnalyzer:

    def __init__(self):
        logging.getLogger("ultralytics").setLevel(logging.ERROR)

        self.model = YOLO("yolo11n.pt")

    def analyze(self, image_path: str):
        results = self.model(image_path, verbose=False)

        detections = []

        for result in results:
            for box in result.boxes:
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])

                object_name = result.names[class_id]

                detections.append({
                    "object": object_name,
                    "confidence": confidence
                })

        return detections