import math

LEFT = 40.0
RIGHT = 88.0
STANDING = 96.0
CROUCHING = 64.0
EPS = 0.001


def shapes(world):
    result = []
    for item in list(world.get("surfaces", [])) + list(world.get("slopes", [])):
        left = float(item["x"])
        right = left + float(item["width"])
        top = float(item["y"])
        end = float(item.get("endY", top))
        bottom = float(item.get("bottomY", top))
        end_bottom = float(item.get("endBottomY", bottom))
        shape = {"id": item["id"], "left": left, "right": right,
                 "top": top, "end": end, "bottom": bottom,
                 "endBottom": end_bottom, "solid": bool(item.get("solid", False))}
        shape["gradient"] = (end - top) / (right - left)
        vertices = [(left, top), (right, end), (right, end_bottom), (left, bottom)]
        axes = [(1.0, 0.0), (0.0, 1.0)]
        if shape["solid"]:
            for i, point in enumerate(vertices):
                other = vertices[(i + 1) % len(vertices)]
                dx, dy = other[0] - point[0], other[1] - point[1]
                length = math.hypot(dx, dy)
                if length > EPS:
                    axes.append((-dy / length, dx / length))
        shape["bounds"] = []
        for nx, ny in axes:
            projections = [px * nx + py * ny for px, py in vertices]
            shape["bounds"].append((nx, ny, min(projections), max(projections)))
        result.append(shape)
    return result


def floor(shape, x):
    left = max(shape["left"], x + LEFT)
    right = min(shape["right"], x + RIGHT)
    if right <= left + EPS:
        return None
    y0 = shape["top"] + (left - shape["left"]) * shape["gradient"]
    y1 = shape["top"] + (right - shape["left"]) * shape["gradient"]
    return min(y0, y1)


def support_gradient(shape, x):
    # When a foot straddles the endpoint, the support is the fixed vertex.
    # Its effective floor is horizontal, not the infinite slope beyond the ledge.
    slope = shape["gradient"]
    if slope < 0.0 and x + RIGHT >= shape["right"] - EPS:
        return 0.0
    if slope > 0.0 and x + LEFT <= shape["left"] + EPS:
        return 0.0
    return slope


def _projection(x, y, height, nx, ny):
    center = (x + (LEFT + RIGHT) * 0.5) * nx + (y - height * 0.5) * ny
    radius = abs(nx) * (RIGHT - LEFT) * 0.5 + abs(ny) * height * 0.5
    return center - radius, center + radius


def penetration(shape, x, y, height):
    best = None
    for nx, ny, low, high in shape["bounds"]:
        a, b = _projection(x, y, height, nx, ny)
        if b <= low + EPS or a >= high - EPS:
            return None
        distance = low - b if b - low < high - a else high - a
        if best is None or abs(distance) < best[0]:
            best = (abs(distance), nx if distance > 0 else -nx,
                    ny if distance > 0 else -ny)
    return best


def sweep(shape, x, y, height, dx, dy):
    enter, leave, normal = -float("inf"), float("inf"), None
    for nx, ny, low, high in shape["bounds"]:
        a, b = _projection(x, y, height, nx, ny)
        velocity = dx * nx + dy * ny
        if abs(velocity) < EPS:
            if b <= low + EPS or a >= high - EPS:
                return None
            continue
        first, last = (low - b) / velocity, (high - a) / velocity
        sign = -1.0
        if first > last:
            first, last, sign = last, first, 1.0
        candidate = (nx * sign, ny * sign)
        if first > enter + EPS:
            enter, normal = first, candidate
        elif abs(first - enter) <= EPS:
            # At the foot of a ramp the side axis and the slope can touch at
            # exactly the same instant. Prefer the actual floor/ceiling normal
            # over the artificial vertical end face, while keeping the latest time.
            enter = max(enter, first)
            if normal is None or abs(candidate[1]) > abs(normal[1]) + EPS:
                normal = candidate
        leave = min(leave, last)
        if enter > leave + EPS:
            return None
    if normal is None or enter < -EPS or enter > 1.0 + EPS or leave <= EPS:
        return None
    return max(0.0, min(1.0, enter)), normal[0], normal[1]


def one_way(shape, x, y, dx, dy):
    # Split the path where a foot crosses an endpoint: each interval is linear.
    times = [0.0, 1.0]
    if abs(dx) > EPS:
        for edge in (shape["left"], shape["right"]):
            for offset in (LEFT, RIGHT):
                t = (edge - x - offset) / dx
                if 0.0 < t < 1.0:
                    times.append(t)
    times = sorted(set(times))
    for start, end in zip(times, times[1:]):
        # Sample just inside the horizontal overlap interval.
        a, b = start + (end - start) * 0.00001, end - (end - start) * 0.00001
        top_a, top_b = floor(shape, x + dx * a), floor(shape, x + dx * b)
        if top_a is None or top_b is None:
            continue
        gap_a, gap_b = y + dy * a - top_a, y + dy * b - top_b
        if gap_a <= EPS and gap_b >= -EPS and gap_b > gap_a + EPS:
            t = a - gap_a * (b - a) / (gap_b - gap_a)
            slope = support_gradient(shape, x + dx * ((a + b) * 0.5))
            length = math.hypot(slope, 1.0)
            return max(start, min(end, t)), slope / length, -1.0 / length
    return None