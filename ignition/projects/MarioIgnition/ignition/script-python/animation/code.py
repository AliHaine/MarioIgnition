import smw

FOLDER = "/system/images/characters/mario_old/"


def update(s):
    speed = abs(smw.high(s["speedX"]))
    number = 1
    if s["spinning"] and not s["onGround"]:
        name = "spin_jump"
        number = (int(s["tick"]) // 2) % 4 + 1
    elif s["sliding"]:
        name = "slide"
    elif s["crouching"]:
        name = "crouch"
    elif not s["onGround"]:
        if int(s["speedY"]) >= 0:
            name = "fall"
        elif int(s["airState"]) == 12:
            name = "run_jump"
        else:
            name = "jump"
    elif s["skidding"]:
        name = "skid"
    elif speed:
        name = "run" if speed >= 47 else "walk"
        if int(s["poseTimer"]) == 0:
            s["walkPose"] = (int(s["walkPose"]) - 1) % 3
            offset = int(s["slopeType"]) | min(7, speed // 8)
            s["poseTimer"] = smw.WALK_TIMER[min(offset, len(smw.WALK_TIMER) - 1)]
        number = int(s["walkPose"]) + 1
    elif int(s["directionY"]) < 0:
        name = "look_up"
    else:
        name = "idle"
    s["animation"] = name
    s["frame"] = number - 1
    s["sprite"] = FOLDER + "%s/mario_%s_%04d.png" % (name, name, number)