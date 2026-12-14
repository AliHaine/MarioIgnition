PLAYER = "[default]player/"
ANIMATION = PLAYER + "animation/"
PHYSICS = PLAYER + "physics/"

PATHS = {
    "direction": PLAYER + "inputs/DirectionX",
    "directionY": PLAYER + "inputs/DirectionY",
    "jump": PLAYER + "inputs/Jump",
    "run": PLAYER + "inputs/Run",
    "spinJump": PLAYER + "inputs/SpinJump",
    "x": PLAYER + "PlayerX",
    "y": PLAYER + "PlayerY",
    "vx": PLAYER + "VelocityX",
    "vy": PLAYER + "VelocityY",
    "onGround": PLAYER + "OnGround",
    "jumpWasPressed": PLAYER + "JumpWasPressed",
    "cameraX": "[default]camera/CameraX",
    "facing": ANIMATION + "Facing",
    "animation": ANIMATION + "State",
    "sprite": ANIMATION + "SpritePath",
    "frame": ANIMATION + "Frame",
    "world": "[default]world/Collisions"
}

# These tags hold simulation state; they are not another game engine.
FIELDS = {
    "speedX": ("SpeedXRaw", "Int4", 0),
    "speedY": ("SpeedYRaw", "Int4", 0),
    "runMeter": ("RunMeter", "Int4", 0),
    "airState": ("AirState", "Int4", 0),
    "crouching": ("IsCrouching", "Boolean", False),
    "sliding": ("IsSliding", "Boolean", False),
    "skidding": ("IsSkidding", "Boolean", False),
    "spinning": ("IsSpinning", "Boolean", False),
    "spinWasPressed": ("SpinWasPressed", "Boolean", False),
    "tick": ("Tick", "Int8", 0),
    "poseTimer": ("PoseTimer", "Int4", 0),
    "walkPose": ("WalkPose", "Int4", 0),
    "runTimer": ("RunPoseTimer", "Int4", 0),
    "slopeType": ("SlopeType", "Int4", 0),
    "groundId": ("GroundId", "String", ""),
    "remainder": ("Remainder", "Float8", 0.0)
}
INITIAL = {}
for _key, (_name, _type, _value) in FIELDS.items():
    PATHS[_key] = PHYSICS + _name
    INITIAL[_key] = _value

INPUTS = ("direction", "directionY", "jump", "run", "spinJump")
OUTPUTS = [name for name in PATHS if name not in INPUTS and name != "world"]


def read():
    names = list(PATHS)
    values = system.tag.readBlocking([PATHS[name] for name in names])
    state = {}
    for name, result in zip(names, values):
        if name in INPUTS:
            state[name] = int(result.value) if result.quality.isGood() else 0
        else:
            if not result.quality.isGood():
                raise ValueError("Lecture impossible : " + PATHS[name])
            state[name] = result.value
    if state["world"] is None:
        raise ValueError("Charger le niveau avec level.load()")
    state["world"] = state["world"].toDict()
    for name in ("jump", "run", "spinJump"):
        state[name] = bool(state[name])
    state["_original"] = dict((name, state[name]) for name in OUTPUTS)
    return state


def write(state):
    changed = [name for name in OUTPUTS if state[name] != state["_original"][name]]
    if not changed:
        return
    results = system.tag.writeBlocking([PATHS[name] for name in changed], [state[name] for name in changed])
    for name, quality in zip(changed, results):
        if not quality.isGood():
            raise ValueError("Ecriture impossible : " + PATHS[name])


def setup():
    # Only creates the missing state tags; existing tags are preserved.
    children = [{"name": name, "tagType": "AtomicTag", "valueSource": "memory",
                 "dataType": data_type, "value": value, "defaultValue": value}
                for name, data_type, value in FIELDS.values()]
    return system.tag.configure(PLAYER.rstrip("/"),
        [{"name": "physics", "tagType": "Folder", "tags": children}], "i")