# Hand Gesture car Game

Jeu d'esquive en 2D contrôlé **par les gestes de la main** grâce à la webcam. Aucun clavier ni manette : la caméra détecte la main avec **MediaPipe**, le programme reconnaît le geste, et la voiture réagit en temps réel dans un jeu développé avec **Pygame**.

**[Voir la vidéo de démonstration]([https://drive.google.com/file/d/1RDXavmYI7aQwOnuHDA-pn-LeowGz98J9/view?usp=sharing])**

---

## Sommaire

1. [Présentation](#présentation)
2. [Fonctionnalités](#fonctionnalités)
3. [Contrôles](#contrôles)
4. [Structure du projet](#structure-du-projet)
5. [Fonctionnement](#fonctionnement)
6. [Prérequis](#prérequis)
7. [Installation](#installation)
8. [Lancement](#lancement)
9. [Technologies](#technologies)

---

## Présentation

Ce projet associe **vision par ordinateur** et **jeu vidéo**. Le joueur pilote une voiture sur une route défilant de droite à gauche et doit éviter les obstacles (croix rouges) qui arrivent à des vitesses variables. Le déplacement se fait uniquement avec la main, devant la webcam.

La partie se termine à la première collision. Le score augmente avec le temps de survie, et la difficulté monte progressivement.

## Fonctionnalités

- Détection de la main en temps réel avec MediaPipe Hands (21 points de repère)
- Reconnaissance de 4 gestes : un doigt levé, cinq doigts, poing fermé, aucune main
- Fenêtre caméra avec les points de la main, le geste détecté et l'action associée
- Jeu Pygame en 800 × 500 pixels à 60 images par seconde
- Obstacles à vitesse aléatoire, au nombre de 5 à l'écran
- Difficulté progressive : un nouveau niveau toutes les 15 secondes (route et obstacles plus rapides)
- Interface de jeu : score, distance, temps, niveau et geste courant
- Écran de fin de partie avec rejeu (touche `R`)
- Libération propre de la caméra et des ressources à la fermeture

## Contrôles

| Geste | Action dans le jeu |
|---|---|
| ☝️ **1 doigt levé** | Monter |
| ✋ **5 doigts ouverts** | Avancer (vers la droite) |
| ✊ **Poing fermé** | Descendre |
| **Aucune main visible** | Stop (la voiture ne bouge plus) |
| **2, 3 ou 4 doigts** | Aucune action |

**Touches clavier**

| Touche | Action |
|---|---|
| `Q` | Quitter (fenêtre de jeu ou fenêtre caméra) |
| `R` | Rejouer (écran de fin de partie) |


## Structure du projet

```
car-game/
├── main.py               # Point d'entrée : caméra, callback des gestes, lancement du jeu
├── gesture_detector.py   # Détection de la main et reconnaissance des gestes (MediaPipe)
├── car_game.py          # Logique du jeu et rendu (Pygame)
├── requirements.txt      # Dépendances (versions figées)
├── .gitignore
└── README.md
```

| Fichier | Rôle |
|---|---|
| `main.py` | Ouvre la webcam, crée le détecteur, affiche l'aperçu caméra et transmet le geste au jeu à chaque image |
| `gesture_detector.py` | Classe `GestureDetector` : analyse une image et renvoie le geste et l'image annotée |
| `car_game.py` | Classes `Player`, `Obstacle`, `Road`, `HUD`, écran de fin et fonction `run_game()` |


## Fonctionnement

```
Webcam ──> OpenCV (image + effet miroir)
              │
              v
   MediaPipe Hands (21 points de la main)
              │
              v
   GestureDetector : comptage des doigts levés
              │      (ONE FINGER / FIVE FINGERS / CLOSED / NO HAND)
              v
   Pygame : déplacement de la voiture, obstacles, collisions, score
```

**Détection des gestes** (`gesture_detector.py`) :
- Pour l'index, le majeur, l'annulaire et l'auriculaire, un doigt est considéré **levé** si son extrémité est plus haute que son articulation intermédiaire (PIP).
- Pour le pouce, la comparaison se fait **horizontalement**, car il ne se lève pas comme les autres doigts.
- Si les quatre doigts sont repliés, le geste est un **poing**.

**Boucle de jeu** (`car_game.py`) : à chaque image, le jeu lit le geste courant, déplace la voiture, fait avancer les obstacles et la route, teste les collisions et met à jour le score. Le score vaut le temps de survie multiplié par 10.

## Prérequis

- **Python 3.10** (version avec laquelle le projet a été testé)
- Une **webcam** fonctionnelle, non utilisée par une autre application
- Un éclairage correct et un fond assez uni, pour une meilleure détection
- Windows, macOS ou Linux

## Installation

```bash
git clone https://github.com/VOTRE_PSEUDO/car-game.git
cd car-game

python -m venv .venv
```

Activez l'environnement virtuel :

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

Puis installez les dépendances :

```bash
pip install -r requirements.txt
```

> Les versions sont **volontairement figées**. Le code utilise l'API `mediapipe.solutions`, et MediaPipe 0.10.9 exige une ancienne version de `protobuf` (3.20.x). Sans cela, l'erreur `'FieldDescriptor' object has no attribute 'label'` apparaît au démarrage.

## Lancement

```bash
python main.py
```

Deux fenêtres s'ouvrent : la fenêtre du **jeu** et la fenêtre de la **caméra**, avec le geste détecté. Placez votre main face à la webcam, à environ 40 à 60 cm.



## Technologies

| Bibliothèque | Version | Usage |
|---|---|---|
| Python | 3.10 | Langage |
| MediaPipe | 0.10.9 | Détection de la main |
| OpenCV | 4.7.0.72 | Capture et affichage de la caméra |
| Pygame | 2.6.1 | Moteur de jeu |
| NumPy | 1.26.4 | Calcul numérique |
| protobuf | 3.20.3 | Compatibilité avec MediaPipe |
