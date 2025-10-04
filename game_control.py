import cv2
import mediapipe as mp
import pyautogui
import time

KEY_ACCELERATE = 'right'  # Accelerate
KEY_BRAKE = 'left'        # Brake

# Delay to prepare
time.sleep(2.0)

controller = {"accelerate": False, "brake": False}

# Mediapipe setup
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
TIP_IDS = [4, 8, 12, 16, 20]

# Finger detection
def fingers_up(hand_landmarks):
    tips_ids = TIP_IDS
    pip_ids = [2, 6, 10, 14, 18]
    lm = hand_landmarks.landmark
    fingers = [False]*5

    # Thumb
    fingers[0] = lm[tips_ids[0]].x < lm[pip_ids[0]].x
    # Other fingers
    for i in range(1,5):
        fingers[i] = lm[tips_ids[i]].y < lm[pip_ids[i]].y

    return fingers


# Main function

def main():
    cap = cv2.VideoCapture(0)

    with mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6
    ) as hands:

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb)

            gesture_text = "No hand"

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                    fingers = fingers_up(hand_landmarks)
                    n_up = sum(fingers)

                    # Accelerate / Brake
        
                    if n_up == 5:  # Open palm
                        gesture_text = "Accelerate"
                        if not controller["accelerate"]:
                            pyautogui.keyDown(KEY_ACCELERATE)
                            controller["accelerate"] = True
                        if controller["brake"]:
                            pyautogui.keyUp(KEY_BRAKE)
                            controller["brake"] = False

                    elif n_up == 0:  # Fist
                        gesture_text = "Brake"
                        if not controller["brake"]:
                            pyautogui.keyDown(KEY_BRAKE)
                            controller["brake"] = True
                        if controller["accelerate"]:
                            pyautogui.keyUp(KEY_ACCELERATE)
                            controller["accelerate"] = False

                    else:  # Neutral
                        gesture_text = "Neutral"
                        if controller["accelerate"]:
                            pyautogui.keyUp(KEY_ACCELERATE)
                            controller["accelerate"] = False
                        if controller["brake"]:
                            pyautogui.keyUp(KEY_BRAKE)
                            controller["brake"] = False

            cv2.putText(frame, f"Gesture: {gesture_text}", (10,40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
            cv2.imshow("Hill Climb Control", frame)

            if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
                break

    cap.release()
    cv2.destroyAllWindows()
    # Release all keys on exit
    pyautogui.keyUp(KEY_ACCELERATE)
    pyautogui.keyUp(KEY_BRAKE)

if __name__ == "__main__":
    main()
