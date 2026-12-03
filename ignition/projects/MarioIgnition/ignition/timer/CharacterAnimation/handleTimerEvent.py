def handleTimerEvent():
    base = "[default]player/"
    folder = "/system/images/characters/mario_old/"

    command, position, ground, velocity, phaseValue = system.tag.readBlocking([
        "[default]inputs/DirectionX",
        "[default]inputs/PlayerX",
        base + "OnGround",
        base + "VelocityY",
        base + "WalkPhase"
    ])

    if not all(q.quality.isGood() for q in (
        position, ground, velocity, phaseValue
    )):
        return

    direction = int(command.value) if command.quality.isGood() else 0
    x = float(position.value)
    vy = float(velocity.value)
    onGround = bool(ground.value)
    walkPhase = float(phaseValue.value or 0.0) % 1.0

    cache = system.util.getGlobals()
    key = "MarioIgnition.SMW.AnimationLastX"

    lastX = cache.get(key, x)
    cache[key] = x

    distance = abs(x - lastX)
    moving = distance > 0.01
    frame = 0

    if not onGround:
        animation = "jump" if vy > 0.0 else "fall"

    elif moving:
        animation = "walk"
        walkPhase = (walkPhase + distance / 120.0) % 1.0
        frame = int(walkPhase * 3)

    else:
        animation = "idle"
        walkPhase = 0.0

    sprite = folder + "%s/mario_%s_%04d.png" % (
        animation,
        animation,
        frame + 1
    )

    paths = [
        base + "PlayerFrame",
        base + "PlayerAnimation",
        base + "PlayerSpritePath",
        base + "WalkPhase"
    ]

    values = [
        frame,
        animation,
        sprite,
        walkPhase
    ]

    if direction in (-1, 1):
        paths.append(base + "PlayerFacing")
        values.append(direction)

    system.tag.writeBlocking(paths, values)