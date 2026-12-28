"""A fixed, hand-authored pose sheet, with no corpus or renderer dependencies.

A human familiar with the artwork estimated these offsets. They are a useful
engineering reference, not an independent blind annotation. There is no
per-design lookup or online correction. All local offsets are left-facing.
"""
# order: hip is the local origin, then neck, eye, far and near hands,
# far and near feet, then up to two action-specific instrument markers.
PROTOTYPE = {
    "fishing": [(0, 0), (-2, -12), (-10, -19), (-16, -8), (-10, -4),
                (-11, 9), (-5, 10), (-35, -21), (-35, 10)],
    "flying": [(0, 0), (-5, -11), (-17, -14), (-21, -5), (-5, 3),
               (2, 11), (12, 9), (-2, -12), (2, -9)],
    "reading": [(0, 0), (-3, -12), (-12, -17), (-16, -5), (-5, -3),
                (-11, 9), (-5, 10), (-10, -10), (0, 0)],
    "playing guitar": [(0, 0), (0, -12), (-9, -20), (-18, -9), (-5, -3),
                       (-7, 11), (7, 11), (-27, -12), (-5, -3)]
}
PLACEMENT = {"fishing": (59, 46), "flying": (52, 37),
             "reading": (57, 46), "playing guitar": (58, 39)}
FROM_LEADING_EDGE = {"fishing": 20, "flying": 25, "reading": 20, "playing guitar": 22}


def points(actor, action, gesture, bounds=None):
    hx, hy = PLACEMENT[action]
    if bounds is not None:
        left, _, _, bottom = bounds
        hx = int(left) + FROM_LEADING_EDGE[action]
        hy = int(bottom) - (15 if action == "flying" and actor == "fox" else 13)
    lift = {"raised": -2, "reaching": -1, "leaning": 0, "resting": 1}[gesture]
    result = []
    for i, (x, y) in enumerate(PROTOTYPE[action]):
        if i == 2 and actor == "fox":
            x -= 1
        if i == 2 and actor == "toad":
            x += 1
            y -= 2
        if i == 3 or (i == 4 and action in ("fishing", "reading")):
            y += lift
        if i == 7 and action != "flying":
            y += lift
        result.append((x + hx, y + hy))
    return result
