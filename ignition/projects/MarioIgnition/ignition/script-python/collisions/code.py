FOOT_LEFT_OFFSET = 32.0
FOOT_RIGHT_OFFSET = 96.0


def resolve(state):
    world = state["world"]

    if world is None:
        raise ValueError("Le tag world/Collisions est vide")

    requestedX = float(state["x"])

    state["x"] = max(
        float(world["minX"]),
        min(requestedX, float(world["maxX"]))
    )

    if state["x"] != requestedX:
        state["vx"] = 0.0

    state["onGround"] = False

    if state["vy"] > 0.0:
        return

    footLeft = state["x"] + FOOT_LEFT_OFFSET
    footRight = state["x"] + FOOT_RIGHT_OFFSET

    previousY = float(state["previousY"])
    nextY = float(state["y"])

    landing = None

    for surface in world["surfaces"]:
        left = float(surface["x"])
        right = left + float(surface["width"])
        top = float(surface["y"])

        overlap = footRight > left and footLeft < right
        crossed = previousY <= top and nextY >= top

        if overlap and crossed:
            if landing is None or top < landing:
                landing = top

    if landing is not None:
        state["y"] = landing
        state["vy"] = 0.0
        state["onGround"] = True