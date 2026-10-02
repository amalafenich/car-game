import cv2
import mediapipe as mp


class GestureDetector:
    """
    Détecte les gestes de la main via MediaPipe Hands.
    Gestes reconnus :
      - "ONE FINGER"    : 1 doigt levé  → monter
      - "FIVE FINGERS"  : 5 doigts      → avancer vite
      - "CLOSED"        : poing fermé   → descendre
      - "NO HAND"       : aucune main   → stop
    """

    # Indices des bouts de doigts (index, majeur, annulaire, auriculaire)
    FINGER_TIPS = [8, 12, 16, 20]
    # Indices des articulations du milieu (pour comparer hauteur)
    FINGER_PIP  = [6, 10, 14, 18]

    def __init__(self, max_hands: int = 1,
                 detection_conf: float = 0.75,
                 tracking_conf: float = 0.65):
        self.mp_hands   = mp.solutions.hands
        self.mp_draw    = mp.solutions.drawing_utils
        self.mp_styles  = mp.solutions.drawing_styles

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_conf,
            min_tracking_confidence=tracking_conf
        )

    # ------------------------------------------------------------------
    # Comptage des doigts levés
    # ------------------------------------------------------------------
    def _count_fingers(self, lm) -> int:
        """Retourne le nombre de doigts levés (0-5)."""
        count = 0

        # Pouce : comparaison horizontale (main droite vue en miroir)
        if lm[4].x < lm[3].x:
            count += 1

        # 4 autres doigts : bout du doigt plus haut que l'articulation PIP
        for tip, pip in zip(self.FINGER_TIPS, self.FINGER_PIP):
            if lm[tip].y < lm[pip].y:
                count += 1

        return count

    def _is_fist(self, lm) -> bool:
        """Retourne True si tous les doigts sont repliés (poing)."""
        for tip, pip in zip(self.FINGER_TIPS, self.FINGER_PIP):
            if lm[tip].y < lm[pip].y:
                return False
        return True

    # ------------------------------------------------------------------
    # Interface publique
    # ------------------------------------------------------------------
    def get_gesture(self, frame):
        """
        Analyse une frame BGR et retourne (gesture: str, frame annoté).

        Parameters
        ----------
        frame : np.ndarray  image BGR provenant d'OpenCV

        Returns
        -------
        gesture : str       nom du geste détecté
        frame   : np.ndarray frame avec landmarks dessinés
        """
        rgb     = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        gesture = "NO HAND"

        if results.multi_hand_landmarks:
            hand_lm = results.multi_hand_landmarks[0]
            lm      = hand_lm.landmark

            # Dessiner les landmarks et les connexions
            self.mp_draw.draw_landmarks(
                frame,
                hand_lm,
                self.mp_hands.HAND_CONNECTIONS,
                self.mp_styles.get_default_hand_landmarks_style(),
                self.mp_styles.get_default_hand_connections_style()
            )

            if self._is_fist(lm):
                gesture = "CLOSED"
            else:
                n = self._count_fingers(lm)
                if n == 1:
                    gesture = "ONE FINGER"
                elif n == 5:
                    gesture = "FIVE FINGERS"
                else:
                    gesture = f"{n} FINGERS"

        return gesture, frame

    def release(self):
        """Libérer les ressources MediaPipe."""
        self.hands.close()
