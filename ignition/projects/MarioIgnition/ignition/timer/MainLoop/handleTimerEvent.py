def handleTimerEvent():
    from java.lang import System

    # Mesurer le temps ecoule entre deux passages.
    clock = system.util.getGlobals()
    now = System.nanoTime()

    key = "MarioIgnitdaion.MainLoopClock"
    last = clock.get(key, now - 20000000)
    clock[key] = now

    state = tags.read()
    state["dt"] = (now - last) / 1000000000.0

    physics.update(state)
    collisions.resolve(state)
    camera.update(state)
    animation.update(state)

    tags.write(state)