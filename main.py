"""
main.py — Point d'entrée du projet Hand Gesture Bike Game
==========================================================

Lancement :
    python main.py

Quitter :
    Appuyez sur Q dans la fenêtre du jeu, ou fermez la fenêtre caméra.

Contrôles :
    1 doigt levé   → Monter
    5 doigts       → Avancer / accélérer
    Poing fermé    → Descendre
    Aucune main    → Stop
"""

import sys
import cv2
from gesture_detector import GestureDetector
from bike_game import run_game


# ─────────────────────────────────────────────
#  Configuration
# ─────────────────────────────────────────────
CAMERA_INDEX      = 0      # 0 = webcam intégrée, 1 = webcam externe
CAMERA_WIDTH      = 640
CAMERA_HEIGHT     = 480
SHOW_CAMERA_WINDOW = True  # Mettre False pour désactiver l'aperçu caméra


# ─────────────────────────────────────────────
#  Initialisation caméra
# ─────────────────────────────────────────────
def init_camera(index: int) -> cv2.VideoCapture:
    cap = cv2.VideoCapture(index)
    if not cap.isOpened():
        print(f"[ERREUR] Impossible d'ouvrir la caméra (index={index}).")
        print("  → Vérifiez que la webcam est branchée et non utilisée par une autre app.")
        sys.exit(1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, 30)
    print(f"[OK] Caméra {index} ouverte ({CAMERA_WIDTH}×{CAMERA_HEIGHT})")
    return cap


# ─────────────────────────────────────────────
#  Callback geste — appelé à chaque frame du jeu
# ─────────────────────────────────────────────
def make_gesture_callback(cap: cv2.VideoCapture,
                           detector: GestureDetector):
    """
    Retourne une fonction get_gesture() sans argument.
    Cette closure capture cap et detector pour y accéder à chaque appel.
    """
    state = {"last_gesture": "NO HAND"}

    # Couleurs pour l'overlay caméra
    COLORS = {
        "ONE FINGER":   (100, 220, 100),   # vert
        "FIVE FINGERS": (100, 180, 255),   # bleu clair
        "CLOSED":       (80,  80,  220),   # rouge-bleu
        "NO HAND":      (160, 160, 160),   # gris
    }
    ACTIONS = {
        "ONE FINGER":   "MOVING UP",
        "FIVE FINGERS": "MOVE FORWARD",
        "CLOSED":       "MOVING DOWN",
        "NO HAND":      "STOP",
    }

    def get_gesture() -> str:
        ret, frame = cap.read()
        if not ret:
            print("[AVERTISSEMENT] Frame caméra manquante.")
            return state["last_gesture"]

        # Miroir horizontal pour une expérience naturelle
        frame = cv2.flip(frame, 1)

        # Détection
        gesture, annotated = detector.get_gesture(frame)
        state["last_gesture"] = gesture

        # ── Affichage de la fenêtre caméra ────────────────────────────
        if SHOW_CAMERA_WINDOW:
            color  = COLORS.get(gesture, (160, 160, 160))
            action = ACTIONS.get(gesture, gesture)

            # Bandeau coloré en haut
            cv2.rectangle(annotated, (0, 0), (CAMERA_WIDTH, 70),
                          color, thickness=-1)
            cv2.putText(annotated, gesture,
                        (10, 35), cv2.FONT_HERSHEY_DUPLEX,
                        0.9, (20, 20, 20), 2, cv2.LINE_AA)
            cv2.putText(annotated, action,
                        (10, 60), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, (40, 40, 40), 1, cv2.LINE_AA)

            # Instruction de sortie
            cv2.putText(annotated, "Press 'q' to quit",
                        (10, CAMERA_HEIGHT - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5, (200, 200, 200), 1, cv2.LINE_AA)

            cv2.imshow("Hand Gesture Detection — Show your hand!", annotated)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                import pygame
                pygame.quit()
                cleanup(cap, detector)
                sys.exit(0)

        return gesture

    return get_gesture


# ─────────────────────────────────────────────
#  Nettoyage des ressources
# ─────────────────────────────────────────────
def cleanup(cap: cv2.VideoCapture, detector: GestureDetector):
    print("[INFO] Fermeture des ressources...")
    detector.release()
    cap.release()
    cv2.destroyAllWindows()
    print("[INFO] Terminé.")


# ─────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────
def main():
    print("=" * 50)
    print("  Hand Gesture Bike Game")
    print("  Contrôles :")
    print("    1 doigt   → Monter")
    print("    5 doigts  → Avancer")
    print("    Poing     → Descendre")
    print("    Aucune main → Stop")
    print("=" * 50)

    cap      = init_camera(CAMERA_INDEX)
    detector = GestureDetector(detection_conf=0.75, tracking_conf=0.65)

    get_gesture = make_gesture_callback(cap, detector)

    try:
        run_game(get_gesture)
    except KeyboardInterrupt:
        print("\n[INFO] Interruption clavier.")
    finally:
        cleanup(cap, detector)


if __name__ == "__main__":
    main()
