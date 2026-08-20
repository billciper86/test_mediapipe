import math
import time

import cv2
import mediapipe as mp
import pyautogui

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    model_complexity=0,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6,
)

SCREEN_W, SCREEN_H = pyautogui.size()

CLICK_THRESHOLD = 35

FRAME_MARGIN = 100

SMOOTHENING = 5
prev_x, prev_y = 0, 0

last_click_time = 0
CLICK_COOLDOWN = 0.4

scroll_mode_prev_y = None

SWIPE_HISTORY_LEN = 6
SWIPE_THRESHOLD = 55
SWIPE_COOLDOWN = 0.6
swipe_x_history = []
last_swipe_time = 0


def kiem_tra_vay_tay(x_hien_tai):
    global swipe_x_history, last_swipe_time

    now = time.time()
    if now - last_swipe_time < SWIPE_COOLDOWN:
        swipe_x_history.clear()
        return None

    swipe_x_history.append(x_hien_tai)
    if len(swipe_x_history) > SWIPE_HISTORY_LEN:
        swipe_x_history.pop(0)

    if len(swipe_x_history) == SWIPE_HISTORY_LEN:
        delta = swipe_x_history[-1] - swipe_x_history[0]
        if abs(delta) > SWIPE_THRESHOLD:
            last_swipe_time = now
            swipe_x_history.clear()
            return "right" if delta > 0 else "left"

    return None


def khoang_cach(diem1, diem2):
    return math.hypot(diem2[0] - diem1[0], diem2[1] - diem1[1])


def ngon_tay_duoi(landmarks, hand_label):
    ket_qua = []
    if hand_label == "Right":
        ket_qua.append(1 if landmarks[4][0] < landmarks[3][0] else 0)
    else:
        ket_qua.append(1 if landmarks[4][0] > landmarks[3][0] else 0)

    for tip_id in [8, 12, 16, 20]:
        ket_qua.append(1 if landmarks[tip_id][1] < landmarks[tip_id - 2][1] else 0)
    return ket_qua


def main():
    global prev_x, prev_y, last_click_time, scroll_mode_prev_y

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("Khong mo duoc webcam.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    cam_w, cam_h = int(cap.get(3)), int(cap.get(4))

    prev_frame_time = time.time()

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        curr_frame_time = time.time()
        fps = 1 / max(curr_frame_time - prev_frame_time, 1e-6)
        prev_frame_time = curr_frame_time

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        cv2.rectangle(
            frame, (FRAME_MARGIN, FRAME_MARGIN),
            (cam_w - FRAME_MARGIN, cam_h - FRAME_MARGIN), (255, 0, 255), 2
        )

        trang_thai = ""

        if result.multi_hand_landmarks:
            hand_landmarks = result.multi_hand_landmarks[0]
            handedness = result.multi_handedness[0]
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            landmarks = [
                (lm.x * cam_w, lm.y * cam_h) for lm in hand_landmarks.landmark
            ]
            hand_label = handedness.classification[0].label

            trang = ngon_tay_duoi(landmarks, hand_label)
            ngon_tro = landmarks[8]
            ngon_cai = landmarks[4]
            ngon_giua = landmarks[12]

            if trang == [0, 1, 0, 0, 0]:
                scroll_mode_prev_y = None
                x = int((ngon_tro[0] - FRAME_MARGIN) / (cam_w - 2 * FRAME_MARGIN) * SCREEN_W)
                y = int((ngon_tro[1] - FRAME_MARGIN) / (cam_h - 2 * FRAME_MARGIN) * SCREEN_H)
                x = max(0, min(SCREEN_W - 1, x))
                y = max(0, min(SCREEN_H - 1, y))

                curr_x = prev_x + (x - prev_x) / SMOOTHENING
                curr_y = prev_y + (y - prev_y) / SMOOTHENING
                pyautogui.moveTo(curr_x, curr_y)
                prev_x, prev_y = curr_x, curr_y

                trang_thai = "Di chuyen chuot"

            elif trang == [0, 1, 1, 0, 0]:
                if scroll_mode_prev_y is not None:
                    delta = scroll_mode_prev_y - ngon_tro[1]
                    if abs(delta) > 5:
                        pyautogui.scroll(int(delta * 2))
                scroll_mode_prev_y = ngon_tro[1]
                trang_thai = "Cuon trang"

            else:
                scroll_mode_prev_y = None

            if trang == [0, 0, 0, 0, 0]:
                wrist_x = landmarks[0][0]
                huong = kiem_tra_vay_tay(wrist_x)
                if huong == "right":
                    pyautogui.hotkey("ctrl", "tab")
                    trang_thai = "VAY PHAI -> Tab ke tiep"
                elif huong == "left":
                    pyautogui.hotkey("ctrl", "shift", "tab")
                    trang_thai = "VAY TRAI -> Tab truoc"
            else:
                swipe_x_history.clear()

            if trang[1] == 1:
                d_click_trai = khoang_cach(ngon_cai, ngon_tro)
                if d_click_trai < CLICK_THRESHOLD:
                    now = time.time()
                    if now - last_click_time > CLICK_COOLDOWN:
                        pyautogui.click(button="left")
                        last_click_time = now
                        trang_thai = "CLICK TRAI"

            if trang[2] == 1:
                d_click_phai = khoang_cach(ngon_cai, ngon_giua)
                if d_click_phai < CLICK_THRESHOLD:
                    now = time.time()
                    if now - last_click_time > CLICK_COOLDOWN:
                        pyautogui.click(button="right")
                        last_click_time = now
                        trang_thai = "CLICK PHAI"

        cv2.putText(
            frame, trang_thai, (10, 40),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2
        )
        cv2.putText(
            frame, f"FPS: {int(fps)}", (cam_w - 130, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 255), 2
        )
        cv2.imshow("test mediapipe", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()