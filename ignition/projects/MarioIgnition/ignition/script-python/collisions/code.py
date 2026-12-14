import collision_geometry as geometry


def _height(s, solids):
    crouching = bool(s["crouching"]) or bool(s["sliding"])
    if s["wasGrounded"]:
        crouching = int(s["directionY"]) > 0
    s["forcedCrouch"] = False
    if not crouching and (s["crouching"] or s["sliding"]):
        for shape in solids:
            if geometry.penetration(shape, s["previousX"], s["previousY"], geometry.STANDING):
                crouching = True
                s["forcedCrouch"] = True
                break
    return geometry.CROUCHING if crouching else geometry.STANDING


def _follow_ground(s, shapes, target_x, target_y):
    if not s["wasGrounded"] or int(s["speedY"]) < 0:
        return target_y
    candidates = []
    for shape in shapes:
        before = geometry.floor(shape, s["previousX"])
        after = geometry.floor(shape, target_x)
        if before is not None and after is not None and abs(before - s["previousY"]) < 0.1:
            candidates.append(after)
    return min(candidates) if candidates else target_y


def _contact(s, nx, ny):
    if ny < -0.4:
        s["speedY"] = 0
    elif ny > 0.4:
        s["speedY"] = 0
        s["blockedAbove"] = True
    else:
        s["speedX"] = 0
        s["vx"] = 0.0


def _move(s, shapes, height, x, y, dx, dy):
    for unused in range(6):
        best = None
        for shape in shapes:
            if shape["solid"]:
                hit = geometry.sweep(shape, x, y, height, dx, dy)
            else:
                hit = geometry.one_way(shape, x, y, dx, dy)
            if hit is not None and (best is None or hit[0] < best[0][0]):
                best = (hit, shape)
        if best is None:
            x, y = x + dx, y + dy
            break
        (time, nx, ny), shape = best
        x, y = x + dx * time, y + dy * time
        _contact(s, nx, ny)
        dx, dy = dx * (1.0 - time), dy * (1.0 - time)
        into = dx * nx + dy * ny
        if into < 0.0:
            dx, dy = dx - into * nx, dy - into * ny
        if abs(dx) + abs(dy) < geometry.EPS:
            break
    return x, y


def _support(s, shapes):
    s["onGround"] = False
    s["groundId"] = ""
    s["slopeType"] = 0
    if int(s["speedY"]) < 0:
        return
    for shape in shapes:
        top = geometry.floor(shape, s["x"])
        if top is None or abs(top - s["y"]) > 0.05:
            continue
        s["y"] = top
        s["onGround"] = True
        s["groundId"] = shape["id"]
        s["airState"] = 0
        slope = geometry.support_gradient(shape, s["x"])
        steepness = abs(slope)
        if steepness > 0.75:
            s["slopeType"] = 40 if slope < 0 else 48
        elif steepness > 0.375:
            s["slopeType"] = 24 if slope < 0 else 32
        elif steepness > 0.01:
            s["slopeType"] = 8 if slope < 0 else 16
        s["speedY"] = 48 if steepness > 0.75 else (32 if steepness > 0.375 else (16 if steepness > 0.01 else 0))
        s["vy"] = 0.0
        return
    if int(s["airState"]) == 0:
        s["airState"] = 36


def resolve(s):
    world = s["world"]
    if world is None:
        raise ValueError("Charger le niveau avec level.load()")
    shapes = geometry.shapes(world)
    solids = [shape for shape in shapes if shape["solid"]]
    height = _height(s, solids)
    s["blockedAbove"] = False

    x, y = float(s["previousX"]), float(s["previousY"])
    target_x = max(float(world["minX"]), min(float(s["x"]), float(world["maxX"])))
    if target_x != float(s["x"]):
        s["speedX"], s["vx"] = 0, 0.0
    target_y = _follow_ground(s, shapes, target_x, float(s["y"]))

    # Recover safely if a newly loaded level places Mario inside a solid.
    for unused in range(4):
        overlap = None
        for shape in solids:
            overlap = geometry.penetration(shape, x, y, height)
            if overlap is not None:
                break
        if overlap is None:
            break
        depth, nx, ny = overlap
        x, y = x + nx * (depth + geometry.EPS), y + ny * (depth + geometry.EPS)
        _contact(s, nx, ny)

    dx, dy = target_x - s["previousX"], target_y - s["previousY"]
    s["x"], s["y"] = _move(s, shapes, height, x, y, dx, dy)
    # A finite slope endpoint can split the path into a flat contact and a slope.
    # Settle down onto the same continuous support after the horizontal sweep.
    ground_y = _follow_ground(s, shapes, s["x"], s["y"])
    if ground_y > s["y"] + geometry.EPS and not s["blockedAbove"]:
        s["x"], s["y"] = _move(s, shapes, height, s["x"], s["y"], 0.0, ground_y - s["y"])
    s["x"] = max(float(world["minX"]), min(s["x"], float(world["maxX"])))
    _support(s, shapes)