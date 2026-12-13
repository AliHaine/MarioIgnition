PLAYER = "[default]player/"
ANIMATION = PLAYER + "animation/"

PATHS = {
    "direction": PLAYER + "inputs/DirectionX",
    "jump": PLAYER + "inputs/Jump",

    "x": PLAYER + "PlayerX",
    "y": PLAYER + "PlayerY",
    "vx": PLAYER + "VelocityX",
    "vy": PLAYER + "VelocityY",
    "onGround": PLAYER + "OnGround",
    "jumpWasPressed": PLAYER + "JumpWasPressed",

    "cameraX": "[default]camera/CameraX",

    "walkPhase": ANIMATION + "WalkPhase",
    "facing": ANIMATION + "Facing",
    "animation": ANIMATION + "State",
    "sprite": ANIMATION + "SpritePath",
    "frame": ANIMATION + "Frame",

    "world": "[default]world/Collisions"
}

OUTPUTS = [
    "x", "y", "vx", "vy",
    "onGround", "jumpWasPressed",
    "cameraX",
    "walkPhase", "facing", "animation", "sprite", "frame"
]


def read():
    names = list(PATHS.keys())

    results = system.tag.readBlocking([
        PATHS[name] for name in names
    ])

    state = {}

    for name, result in zip(names, results):
        if name in ("direction", "jump"):
            state[name] = (
                int(result.value) if result.quality.isGood() else 0
            )
        else:
            if not result.quality.isGood():
                raise ValueError(
                    "Lecture impossible : %s (%s)"
                    % (PATHS[name], result.quality)
                )

            state[name] = result.value

    state["jump"] = state["jump"] != 0

    return state


def write(state):
    results = system.tag.writeBlocking(
        [PATHS[name] for name in OUTPUTS],
        [state[name] for name in OUTPUTS]
    )

    for name, quality in zip(OUTPUTS, results):
        if not quality.isGood():
            raise ValueError(
                "Ecriture impossible : %s (%s)"
                % (PATHS[name], quality)
            )