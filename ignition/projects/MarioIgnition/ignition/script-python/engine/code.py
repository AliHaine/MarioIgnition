import smw
import tags
import physics
import collisions
import camera
import animation

_CLOCK = "MarioIgnition.SMW.FixedClock.v1"


def tick():
    from java.lang import System

    clock = system.util.getGlobals()
    now = System.nanoTime()
    previous = clock.get(_CLOCK)
    clock[_CLOCK] = now
    if previous is None:
        return

    state = tags.read()
    elapsed = max(0.0, min((now - previous) / 1000000000.0, 0.25))
    accumulator = float(state["remainder"]) + elapsed
    steps = min(16, int(accumulator / smw.STEP))

    for unused in range(steps):
        state["tick"] = int(state["tick"]) + 1
        state["runTimer"] = max(0, int(state["runTimer"]) - 1)
        state["poseTimer"] = max(0, int(state["poseTimer"]) - 1)
        physics.move(state)
        collisions.resolve(state)
        physics.update(state)
        animation.update(state)

    state["remainder"] = max(0.0, min(accumulator - steps * smw.STEP, smw.STEP))
    camera.update(state)
    tags.write(state)


def reset():
    # Run manually from the Designer Script Console: engine.reset()
    definitions = tags.INITIAL
    paths = [tags.PATHS[name] for name in definitions]
    values = [definitions[name] for name in definitions]
    paths += [tags.PATHS[name] for name in ("x", "y", "cameraX", "vx", "vy", "onGround", "jumpWasPressed")]
    values += [128.0, 648.0, 0.0, 0.0, 0.0, True, False]
    results = system.tag.writeBlocking(paths, values)
    system.util.getGlobals().pop(_CLOCK, None)
    return results