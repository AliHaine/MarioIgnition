import smw


def move(s):
    s["previousX"] = float(s["x"])
    s["previousY"] = float(s["y"])
    s["wasGrounded"] = bool(s["onGround"])
    s["previousGround"] = s["groundId"]
    s["x"] += smw.high(s["speedX"]) * 0.25
    s["y"] += int(s["speedY"]) * 0.25


def _meter(s, mode):
    value = max(0, int(s["runMeter"]) + (-1, -1, 2)[mode])
    if value >= 112:
        value = 112
        mode += 1
    s["runMeter"] = value
    return mode


def _drag(s, airborne=False):
    slope = int(s["slopeType"])
    index = slope // 4
    target = smw.s16(smw.BASE[index] | (smw.BASE[index + 1] << 8))
    offset = slope // 2
    if smw.high(s["speedX"]) < smw.high(target):
        offset += 2
    amount = smw.s16(smw.FRICTION[offset // 2])
    value = smw.s16(int(s["speedX"]) + amount)
    if smw.s16((value - target) ^ amount) < 0:
        s["speedX"] = value
    else:
        s["speedX"] = target


def _horizontal(s):
    direction = int(s["direction"])
    grounded = bool(s["onGround"])
    vx = smw.high(s["speedX"])
    slope = int(s["slopeType"])
    s["skidding"] = False

    if s["sliding"]:
        _meter(s, 0)
        if slope:
            accel = smw.s16(smw.ACCEL[(118 + slope // 4) // 2])
            target = smw.s8(smw.LIMIT[135 + slope // 8])
            difference = smw.s8(vx - target)
            if difference and smw.s8(difference ^ target) < 0:
                s["speedX"] = smw.s16(int(s["speedX"]) + accel)
            else:
                _drag(s)
        elif grounded:
            _drag(s)
            if smw.high(s["speedX"]) == 0:
                s["sliding"] = False
        return

    if direction not in (-1, 1) or (grounded and s["crouching"]):
        _meter(s, 0)
        if grounded:
            _drag(s)
        return

    s["facing"] = direction
    side = 1 if direction > 0 else 0
    offset = slope | (side * 4)
    if vx and (vx < 0) != (direction < 0):
        s["skidding"] = grounded
        offset += 144

    mode = 1 if s["run"] else 0
    if s["run"]:
        offset += 2
        if abs(vx) >= 35 and (grounded or int(s["airState"]) == 12):
            mode = 2
            if grounded:
                s["runTimer"] = 16
    mode = _meter(s, mode)
    target = smw.s8(smw.LIMIT[slope | (mode * 2) | side])
    difference = smw.s8(vx - target)
    if difference and smw.s8(difference ^ target) < 0:
        s["speedX"] = smw.s16(int(s["speedX"]) + smw.s16(smw.ACCEL[offset // 2]))
    else:
        _drag(s, not grounded)


def update(s):
    jump = bool(s["jump"])
    spin = bool(s["spinJump"])
    new_jump = jump and not bool(s["jumpWasPressed"])
    new_spin = spin and not bool(s["spinWasPressed"])
    grounded = bool(s["onGround"])
    down = int(s["directionY"]) > 0

    if grounded:
        s["spinning"] = False
        if down and int(s["slopeType"]) != 0:
            s["sliding"] = True
        if int(s["direction"]) in (-1, 1) and not down:
            s["sliding"] = False
        s["crouching"] = (down and not s["sliding"]) or bool(s.get("forcedCrouch", False))
        can_spin = new_spin and not s.get("forcedCrouch", False)
        if (new_jump or can_spin) and not s.get("blockedAbove", False):
            index = min(7, abs(smw.high(s["speedX"])) // 8) * 2
            if can_spin:
                index += 1
                s["spinning"] = True
                s["crouching"] = False
            s["speedY"] = smw.s8(smw.JUMP[index])
            s["airState"] = 12 if int(s["runMeter"]) >= 112 else 11
            s["onGround"] = False
            s["sliding"] = False

    _horizontal(s)
    gravity = 3 if jump or spin else 6
    vy = int(s["speedY"])
    if vy >= 0:
        vy = min(vy, 64)
        if int(s["airState"]) == 11:
            s["airState"] = 36
    s["speedY"] = vy + gravity
    s["jumpWasPressed"] = jump
    s["spinWasPressed"] = spin
    s["vx"] = smw.high(s["speedX"]) * 0.25 * smw.HZ
    s["vy"] = -int(s["speedY"]) * 0.25 * smw.HZ