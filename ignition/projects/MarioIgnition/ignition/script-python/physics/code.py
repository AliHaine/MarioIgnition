MOVE_SPEED = 300.0
JUMP_SPEED = 800.0
GRAVITY = 2800.0
FALL_GRAVITY = 4200.0

def update(state):
    dt = max(0.0, min(float(state["dt"]), 0.05))

    state["previousX"] = float(state["x"])
    state["previousY"] = float(state["y"])

    direction = int(state["direction"])
    if direction not in (-1, 1):
        direction = 0

    pressed = bool(state["jump"])
    wasPressed = bool(state["jumpWasPressed"])
    wasGrounded = bool(state["onGround"])

    vx = direction * MOVE_SPEED
    vy = float(state["vy"])

    if pressed and not wasPressed and wasGrounded:
        vy = JUMP_SPEED

    gravity = GRAVITY if vy > 0.0 else FALL_GRAVITY
    vy -= gravity * dt

    state["x"] = state["previousX"] + vx * dt
    state["y"] = state["previousY"] - vy * dt

    state["vx"] = vx
    state["vy"] = vy
    state["jumpWasPressed"] = pressed

    state["onGround"] = False