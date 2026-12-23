"""Check Party Street multi-tile objects across Hunny layers during packaging."""

# The terrain, furniture and props atlases are 20 cells wide.
TREES = (1, 4, 7, 11, 14, 84, 91)
RECTANGLES = (
    *((tree, 3, 4) for tree in TREES),
    (1165, 2, 2), (1205, 2, 2),  # beds
    (1266, 3, 3), (1271, 3, 3),  # hearths
    (1574, 2, 1),  # wall cabinet
    (1748, 2, 1),  # hay bale
    (1492, 2, 2),  # folding screen
    (907, 3, 1), (910, 3, 1), (913, 2, 1),  # flower boxes
    (1275, 2, 3), (1959, 2, 1),  # bookcase and landscape
    *((top, 1, 2) for top in (1341, 1342, 1343, 1344, 1345, 1346, 1348, 1349, 1350)),
)


# Eight columns on the cabin sheet. Each occupied or vacant seat spans 2x2.
CABIN_SEATS = {2001 + i // 4 * 16 + i % 4 * 2 for i in range(11)}


def check_stamps(name, width, layers, solids):
    # Check from every fragment so deleting the top-left tile also fails.
    cells = set()
    for layer in layers:
        for index, tile in enumerate(layer["tiles"]):
            if tile:
                cells.add((index % width, index // width, tile))
    if any(t == 897 for _, _, t in cells):
        raise ValueError(f"{name} uses the obsolete planter fragment 897. Use 907–909, 910–912 or 913–914.")
    stamps = [(t, w, h, 20) for t, w, h in RECTANGLES]
    if name == "plane":
        stamps.extend((t, 2, 2, 8) for t in CABIN_SEATS)
    for top, w, h, stride in stamps:
        offsets = {top + dy * stride + dx: (dx, dy) for dy in range(h) for dx in range(w)}
        origins = {(x - offsets[t][0], y - offsets[t][1]) for x, y, t in cells if t in offsets}
        for x, y in sorted(origins):
            for tile, (dx, dy) in offsets.items():
                if (x + dx, y + dy, tile) not in cells:
                    raise ValueError(f"{name} has an incomplete stamp {top} at ({x},{y}), "
                                     f"missing tile {tile} at ({x+dx},{y+dy})")
            if top in (907, 910, 913, 1748) and not all(t in solids for t in offsets):
                raise ValueError(f"{name} needs a solid footprint for stamp {top} at ({x},{y})")
            if top in CABIN_SEATS and not all(t in solids for t in offsets):
                raise ValueError(f"Cabin seat at ({x},{y}) needs a solid footprint")
            foot = top + (h - 1) * stride + w // 2
            if (top in TREES or w == 1) and foot not in solids:
                raise ValueError(f"{name} needs a solid base tile {foot} at ({x+w//2},{y+h-1})")
