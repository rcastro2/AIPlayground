# pip install opencv-python mediapipe pyautogui

import math
import time
import cv2
import mediapipe as mp
import pyautogui

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False

SCREEN_W, SCREEN_H = pyautogui.size()
PINCH_THRESHOLD_PX = 25.0
CLICK_COOLDOWN_SEC = 0.35
SMOOTHING = 0.35  # 0 = frozen, 1 = no smoothing


def point_distance(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def clamp(val, low, high):
    return max(low, min(high, val))


BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path="hand_landmarker.task"),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=2,
)

with HandLandmarker.create_from_options(options) as landmarker:
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Could not open webcam")
        raise SystemExit(1)

    last_timestamp_ms = -1
    last_click_time = 0.0
    pinch_active = False
    smooth_x = None
    smooth_y = None

    while True:
        success, frame = cap.read()
        if not success:
            print("Failed to read frame")
            break

        # Mirror the webcam image
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        # Convert BGR (OpenCV) -> RGB (MediaPipe)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Ensure strictly increasing timestamps for VIDEO mode
        timestamp_ms = time.monotonic_ns() // 1_000_000
        if timestamp_ms <= last_timestamp_ms:
            timestamp_ms = last_timestamp_ms + 1
        last_timestamp_ms = timestamp_ms

        result = landmarker.detect_for_video(mp_image, timestamp_ms)

        if result.hand_landmarks:
            for hand_landmarks in result.hand_landmarks:
                for landmark in hand_landmarks:
                    lx = int(landmark.x * w)
                    ly = int(landmark.y * h)
                    cv2.circle(frame, (lx, ly), 5, (0, 255, 0), -1)

            primary_hand = result.hand_landmarks[0]
            pointer_px = (primary_hand[8].x * w, primary_hand[8].y * h)
            thumb_px = (primary_hand[4].x * w, primary_hand[4].y * h)

            raw_screen_x = clamp(pointer_px[0] * SCREEN_W / w, 0, SCREEN_W - 1)
            raw_screen_y = clamp(pointer_px[1] * SCREEN_H / h, 0, SCREEN_H - 1)

            if smooth_x is None or smooth_y is None:
                smooth_x, smooth_y = raw_screen_x, raw_screen_y
            else:
                smooth_x = smooth_x + SMOOTHING * (raw_screen_x - smooth_x)
                smooth_y = smooth_y + SMOOTHING * (raw_screen_y - smooth_y)

            pyautogui.moveTo(smooth_x, smooth_y)

            is_pinching = point_distance(pointer_px, thumb_px) < PINCH_THRESHOLD_PX
            now = time.monotonic()

            if is_pinching and not pinch_active and (now - last_click_time) >= CLICK_COOLDOWN_SEC:
                print("click")
                pyautogui.click(smooth_x, smooth_y)
                last_click_time = now

            pinch_active = is_pinching
        else:
            pinch_active = False
            smooth_x = None
            smooth_y = None

        cv2.imshow("MediaPipe Hand Tracking", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
