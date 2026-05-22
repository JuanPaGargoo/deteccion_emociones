"""Modulo 2: Deteccion facial con MediaPipe."""
from dataclasses import dataclass
import cv2
import mediapipe as mp


@dataclass
class Rostro:
    x: int
    y: int
    w: int
    h: int
    score: float


class DetectorFacial:
    def __init__(self, confianza_min=0.5, modelo=0):
        self._mp_fd = mp.solutions.face_detection
        self.detector = self._mp_fd.FaceDetection(
            min_detection_confidence=confianza_min,
            model_selection=modelo,
        )

    def detectar(self, frame_bgr):
        h, w = frame_bgr.shape[:2]
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        resultados = self.detector.process(rgb)
        rostros = []
        if not resultados.detections:
            return rostros
        for det in resultados.detections:
            bbox = det.location_data.relative_bounding_box
            x = max(0, int(bbox.xmin * w))
            y = max(0, int(bbox.ymin * h))
            bw = min(w - x, int(bbox.width * w))
            bh = min(h - y, int(bbox.height * h))
            if bw <= 0 or bh <= 0:
                continue
            rostros.append(Rostro(x, y, bw, bh, float(det.score[0])))
        return rostros

    def cerrar(self):
        self.detector.close()
