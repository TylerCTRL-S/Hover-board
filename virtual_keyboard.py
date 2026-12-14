import math
import shutil
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision
from pynput.keyboard import Controller

MODEL_PATH = Path(__file__).with_name("hand_landmarker.task")
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"


def ensure_model():
    if MODEL_PATH.is_file() and MODEL_PATH.stat().st_size > 0:
        return

    print("Downloading the hand landmark model...")
    temporary_model = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=MODEL_PATH.parent, suffix=".task.tmp", delete=False
        ) as model_file:
            temporary_model = Path(model_file.name)
            with urlopen(MODEL_URL, timeout=60) as response:
                shutil.copyfileobj(response, model_file)
        temporary_model.replace(MODEL_PATH)
    finally:
        if temporary_model is not None and temporary_model.exists():
            temporary_model.unlink()


ensure_model()
hand_landmarker_options = vision.HandLandmarkerOptions(
    base_options=mp_python.BaseOptions(model_asset_path=str(MODEL_PATH)),
    running_mode=vision.RunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.4,
    min_hand_presence_confidence=0.4,
    min_tracking_confidence=0.4,
)
hands = vision.HandLandmarker.create_from_options(hand_landmarker_options)
keyboard = Controller()
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    hands.close()
    raise RuntimeError("Could not open the default webcam.")

text = ""
class Button():
    def __init__(self, pos, text, size=(80, 70)):
        self.pos = pos
        self.size = size
        self.text = text
keys = [["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P","CL"],
        ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";","SP"],
        ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/","APR"]]
keys1 = [["q", "w", "e", "r", "t", "y", "u", "i", "o", "p","CL"],
        ["a", "s", "d", "f", "g", "h", "j", "k", "l", ";","SP"],
        ["z", "x", "c", "v", "b", "n", "m", ",", ".", "/","APR"]]
      


def drawAll(img, buttonList):
    for button in buttonList:
        x, y = button.pos
        w, h = button.size
        cv2.rectangle(img, button.pos, (x + w, y + h), (96, 96, 96), cv2.FILLED)
        cv2.putText(img, button.text, (x +10, y + 40),
                    cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 255), 2)
    return img



buttonList = []
buttonList1 = []
list=[]

for i in range(len(keys)):
        for j, key in enumerate(keys[i]):
          buttonList.append(Button([90 * j + 10, 80 * i + 10], key))
for i in range(len(keys1)):
         for j, key in enumerate(keys1[i]):
          buttonList1.append(Button([90 * j + 10, 80 * i + 10], key))

app=0      
delay=0
        
def calculate_distance(x1, y1, x2, y2):
    distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    return distance

try:
    while True:
        success, frame = cap.read()
        if not success or frame is None:
            raise RuntimeError("Could not read a frame from the webcam.")

        frame = cv2.resize(frame, (1000, 580))
        frame = cv2.flip(frame, 1)
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img)
        results = hands.detect_for_video(
            mp_image, time.monotonic_ns() // 1_000_000
        )
        landmarks = []

        if app == 0:
            frame = drawAll(frame, buttonList)
            buttons = buttonList
            layout = "up"
        else:
            frame = drawAll(frame, buttonList1)
            buttons = buttonList1
            layout = "down"

        if results.hand_landmarks:
            for hand_landmarks in results.hand_landmarks:
                for landmark_id, landmark in enumerate(hand_landmarks):
                    frame_height, frame_width, _ = frame.shape
                    cx = int(landmark.x * frame_width)
                    cy = int(landmark.y * frame_height)
                    landmarks.append([landmark_id, cx, cy])

        if len(landmarks) >= 18:
            x5, y5 = landmarks[5][1], landmarks[5][2]
            x17, y17 = landmarks[17][1], landmarks[17][2]
            x, y = landmarks[8][1], landmarks[8][2]
            x2, y2 = landmarks[6][1], landmarks[6][2]
            x3, y3 = landmarks[4][1], landmarks[4][2]
            palm_width = calculate_distance(x5, y5, x17, y17)
            pinch_distance = calculate_distance(x, y, x3, y3)
            pinch_threshold = max(25, palm_width * 0.35)

            cv2.circle(frame, (x, y), 12, (255, 0, 255), cv2.FILLED)
            cv2.circle(frame, (x3, y3), 12, (255, 0, 255), cv2.FILLED)

            if y2 > y:
                for button in buttons:
                    xb, yb = button.pos
                    wb, hb = button.size

                    if xb < x < xb + wb and yb < y < yb + hb:
                        cv2.rectangle(
                            frame,
                            (xb - 5, yb - 5),
                            (xb + wb + 5, yb + hb + 5),
                            (160, 160, 160),
                            cv2.FILLED,
                        )
                        cv2.putText(
                            frame,
                            button.text,
                            (xb + 20, yb + 65),
                            cv2.FONT_HERSHEY_PLAIN,
                            4,
                            (255, 255, 255),
                            4,
                        )
                        if pinch_distance < pinch_threshold and delay == 0:
                            key = button.text
                            cv2.rectangle(
                                frame,
                                (xb - 5, yb - 5),
                                (xb + wb + 5, yb + hb + 5),
                                (255, 255, 255),
                                cv2.FILLED,
                            )
                            cv2.putText(
                                frame,
                                key,
                                (xb + 20, yb + 65),
                                cv2.FONT_HERSHEY_PLAIN,
                                4,
                                (0, 0, 0),
                                4,
                            )

                            if key == "SP":
                                text += " "
                                keyboard.press(" ")
                                keyboard.release(" ")
                            elif key == "CL":
                                text = text[:-1]
                                keyboard.press("\b")
                                keyboard.release("\b")
                            elif key == "APR":
                                app = 1 if layout == "up" else 0
                            else:
                                text += key
                                keyboard.press(key)
                                keyboard.release(key)
                            delay = 1

        if delay != 0:
            delay += 1
            if delay > 10:
                delay = 0

        status = "Hand detected" if results.hand_landmarks else "Show one hand to the camera"
        if text:
            cv2.putText(
                frame,
                text[-50:],
                (10, 535),
                cv2.FONT_HERSHEY_PLAIN,
                1.5,
                (0, 0, 0),
                4,
            )
            cv2.putText(
                frame,
                text[-50:],
                (10, 535),
                cv2.FONT_HERSHEY_PLAIN,
                1.5,
                (255, 255, 255),
                1,
            )
        cv2.putText(
            frame,
            status,
            (10, 565),
            cv2.FONT_HERSHEY_PLAIN,
            1.5,
            (0, 0, 0),
            4,
        )
        cv2.putText(
            frame,
            status,
            (10, 565),
            cv2.FONT_HERSHEY_PLAIN,
            1.5,
            (255, 255, 255),
            1,
        )
        cv2.imshow("virtual keyboard", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    cap.release()
    hands.close()
    cv2.destroyAllWindows()
    
