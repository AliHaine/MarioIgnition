def handleTimerEvent():
    from java.lang import System

    base = "[default]player/"

    cache = system.util.getGlobals()
    now = System.nanoTime()
    last = cache.get("MarioIgnition.PhysicsClock", now - 20000000)
    cache["MarioIgnition.PhysicsClock"] = now

    dt = min(0.05, max(0.0, (now - last) / 1000000000.0))

    command, jump, position, height, velocity, ground, previous, cameraValue = system.tag.readBlocking([
        "[default]inputs/DirectionX",
        "[default]inputs/Jump",
        "[default]inputs/PlayerX",
        base + "JumpHeight",
        base + "VelocityY",
        base + "OnGround",
        base + "JumpWasPressed",
        base + "CameraX"
    ])

    if not all(q.quality.isGood() for q in (
        position, height, velocity, ground, previous, cameraValue
    )):
        return

    direction = int(command.value) if command.quality.isGood() else 0
    pressed = jump.quality.isGood() and int(jump.value) != 0

    x = float(position.value)
    h = float(height.value)
    vy = float(velocity.value)
    onGround = bool(ground.value)
    camera = float(cameraValue.value)

    if direction in (-1, 1):
        x += direction * 300.0 * dt

    x = max(0.0, min(x, 20480.0 - 128.0))

    if onGround:
        h = 0.0
        vy = 0.0

    if pressed and not bool(previous.value) and onGround:
        vy = 650.0
        onGround = False

    if not onGround:
        vy -= 1800.0 * dt
        h += vy * dt

        if h <= 0.0:
            h = 0.0
            vy = 0.0
            onGround = True

    screenX = x - camera

    if screenX > 768.0:
        camera = x - 768.0
    elif screenX < 512.0:
        camera = x - 512.0

    camera = max(0.0, min(camera, 20480.0 - 1280.0))

    system.tag.writeBlocking([
        "[default]inputs/PlayerX",
        base + "JumpHeight",
        base + "VelocityY",
        base + "OnGround",
        base + "JumpWasPressed",
        base + "CameraX"
    ], [
        x,
        h,
        vy,
        onGround,
        pressed,
        camera
    ])