SPRITE_FOLDER = "/system/images/characters/mario_old/"
WALK_CYCLE_DISTANCE = 120.0


def update(state):
    direction = int(state["direction"])

    if direction in (-1, 1):
        state["facing"] = direction

    distance = abs(
        float(state["x"]) - float(state["previousX"])
    )

    phase = float(state["walkPhase"]) % 1.0
    frame = 0

    if not state["onGround"]:
        animation = "jump" if state["vy"] > 0.0 else "fall"

    elif distance > 0.01:
        animation = "walk"
        phase = (
            phase + distance / WALK_CYCLE_DISTANCE
        ) % 1.0
        frame = int(phase * 3)

    else:
        animation = "idle"
        phase = 0.0

    state["animation"] = animation
    state["frame"] = frame
    state["walkPhase"] = phase

    state["sprite"] = (
        SPRITE_FOLDER
        + "%s/mario_%s_%04d.png"
        % (animation, animation, frame + 1)
    )