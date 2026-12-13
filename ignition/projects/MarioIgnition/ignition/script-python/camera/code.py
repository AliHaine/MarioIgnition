VIEW_WIDTH = 1280.0
SPRITE_WIDTH = 128.0

FOLLOW_LEFT = 512.0
FOLLOW_RIGHT = 768.0


def update(state):
    cameraX = float(state["cameraX"])

    # Suivre le centre du personnage.
    centerX = float(state["x"]) + SPRITE_WIDTH / 2.0
    screenX = centerX - cameraX

    if screenX > FOLLOW_RIGHT:
        cameraX = centerX - FOLLOW_RIGHT
    elif screenX < FOLLOW_LEFT:
        cameraX = centerX - FOLLOW_LEFT

    # Limites de la zone actuellement jouable.
    rightEdge = float(state["world"]["maxX"]) + SPRITE_WIDTH
    maxCameraX = max(0.0, rightEdge - VIEW_WIDTH)

    state["cameraX"] = max(0.0, min(cameraX, maxCameraX))