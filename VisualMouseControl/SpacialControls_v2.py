# pip install opencv-python mediapipe pyautogui

import math
import time
import cv2
import mediapipe as mp
import pyautogui

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False

SCREEN_W, SCREEN_H = pyautogui.size()

# Default normalized active box in mirrored webcam coordinates (0.0 to 1.0)
DEFAULT_BOX = (0.20, 0.15, 0.80, 0.75)  # (min_x, min_y, max_x, max_y)
box_min_x, box_min_y, box_max_x, box_max_y = DEFAULT_BOX

# Calibration state: 0 = idle, 1 = waiting for top-left point, 2 = waiting for bottom-right point
calibration_step = 0
pending_top_left = None

PINCH_THRESHOLD_PX = 25.0
CLICK_COOLDOWN_SEC = 0.35
SMOOTHING = 0.35  # 0 = frozen, 1 = no smoothing


def point_distance(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def clamp(val, low, high):
    return max(low, min(high, val))


def normalize_to_box(norm_val, low, high):
    if high <= low:
        return 0.0
    return clamp((norm_val - low) / (high - low), 0.0, 1.0)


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

        primary_tip = None
        if result.hand_landmarks:
            for hand_landmarks in result.hand_landmarks:
                for landmark in hand_landmarks:
                    lx = int(landmark.x * w)
                    ly = int(landmark.y * h)
                    cv2.circle(frame, (lx, ly), 5, (0, 255, 0), -1)

            primary_hand = result.hand_landmarks[0]
            pointer_lm = primary_hand[8]
            thumb_lm = primary_hand[4]
            primary_tip = (pointer_lm.x, pointer_lm.y)

            pointer_px = (pointer_lm.x * w, pointer_lm.y * h)
            thumb_px = (thumb_lm.x * w, thumb_lm.y * h)

            norm_x = normalize_to_box(pointer_lm.x, box_min_x, box_max_x)
            norm_y = normalize_to_box(pointer_lm.y, box_min_y, box_max_y)

            raw_screen_x = norm_x * (SCREEN_W - 1)
            raw_screen_y = norm_y * (SCREEN_H - 1)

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

        # Draw active cursor zone
        cv2.rectangle(
            frame,
            (int(box_min_x * w), int(box_min_y * h)),
            (int(box_max_x * w), int(box_max_y * h)),
            (255, 200, 0),
            2,
        )

        # On-screen status / calibration prompt
        if calibration_step == 1:
            status_text = "Calibrate: hold index at TOP-LEFT, press 'c'"
        elif calibration_step == 2:
            status_text = "Calibrate: hold index at BOTTOM-RIGHT, press 'c'"
        else:
            status_text = "'c': calibrate box | 'r': reset | 'q': quit"

        cv2.putText(
            frame,
            status_text,
            (15, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2,
        )

        cv2.imshow("MediaPipe Hand Tracking", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord("r"):
            box_min_x, box_min_y, box_max_x, box_max_y = DEFAULT_BOX
            calibration_step = 0
            pending_top_left = None
            print("Reset active box to default")
        elif key == ord("c"):
            if calibration_step == 0:
                calibration_step = 1
                pending_top_left = None
                print("Move index finger to top-left of active zone and press 'c'")
            elif calibration_step == 1:
                if primary_tip is not None:
                    pending_top_left = primary_tip
                    calibration_step = 2
                    print("Now move index finger to bottom-right of active zone and press 'c'")
                else:
                    print("No hand detected—keep your hand visible and press 'c'")
            elif calibration_step == 2:
                if primary_tip is not None and pending_top_left is not None:
                    x1, y1 = pending_top_left
                    x2, y2 = primary_tip
                    new_min_x, new_max_x = sorted((x1, x2))
                    new_min_y, new_max_y = sorted((y1, y2))
                    # Guard against accidental near-zero width/height boxes
                    if (new_max_x - new_min_x) >= 0.08 and (new_max_y - new_min_y) >= 0.08:
                        box_min_x, box_min_y, box_max_x, box_max_y = (
                            new_min_x,
                            new_min_y,
                            new_max_x,
                            new_max_y,
                        )
                        print(
                            f"Updated box: ({box_min_x:.2f}, {box_min_y:.2f}) to ({box_max_x:.2f}, {box_max_y:.2f})"
                        )
                    else:
                        print("Calibration box too small—try again")
                    calibration_step = 0
                    pending_top_left = None
                else:
                    print("No hand detected—keep your hand visible and press 'c'")

    cap.release()
    cv2.destroyAllWindows()
