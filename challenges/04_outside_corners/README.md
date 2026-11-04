# Challenge 4: Outside Corners

## Goal

When the wall on the robot's side ends, wrap round the end of it and keep
following it.

## Test Maze

A lone wall in a box. The robot starts in `S` **facing right**, following the
lone wall above it (its left).

```text
+---+---+---+---+---+
|                   |
+   +---+---+---+   +
| S                 |
+---+---+---+---+---+
```

A correct robot wraps left round the right-hand end of the lone wall, drives
back along the top, wraps left round the left-hand end, and repeats.

## Before

At the end of the lone wall the robot drives straight on to the outer wall and
turns right. It goes round the outside of the box and never follows the other
side of the lone wall.

## Write

**`side_lost(side)`**, under `# Challenge 4:` (uses `global wall_seen, far_count`)

While the robot follows a wall, the side reads `SIDE_TARGET_MM`, give or take a
little. Where the wall ends, the reading suddenly jumps by a tile or more (to
the next wall, or to nothing). That jump is the outside corner.

- If `abs(side - SIDE_TARGET_MM) <= SIDE_BAND_MM`, the robot is following the
  wall: set `wall_seen = True` and `far_count = 0`, and return False.
- If `wall_seen` and not `wall_beside(side)`, the wall has jumped away: add 1
  to `far_count` and return `far_count >= NIB_CONFIRM_READS`.
- Otherwise set `far_count = 0` and return False.

**`forget_wall()`**, under `# Challenge 4:`

- Set `wall_seen = False` and `far_count = 0`.

**`outside_corner()`**, under `# Challenge 4:`

1. `drive_for(BASE_SPEED, NIB_BEFORE_MS)`. If it
   returns False, return.
2. Up to twice:
   - `turn(WALL_SIGN * 90)`, which turns toward the wall.
   - If `front_blocked(robot.front_mm())`, stop.
   - `drive_for(...)` for `TILE_MS`. If it returns False, stop.
   - If the side wall is back (`wall_beside(robot.side_mm())`), stop.
3. `side_pid.reset()` and `forget_wall()`.

**`turn_away()`**, under `# Challenge 4:`

- `forget_wall()`.

## Learn

- **Look for a jump, not a number:** the wall was at `SIDE_TARGET_MM` and is
  now a tile or more further. That works whatever is beyond the corner.
- **Debouncing:** one odd reading isn't a corner. It must read far
  `NIB_CONFIRM_READS` times in a row.
- **Remembering between passes:** `global` lets a function change `wall_seen`
  and `far_count`.
- **Why `wall_seen`:** straight after turning away from a wall, the side is
  open, but the robot wasn't following a wall there. That isn't an outside
  corner.
- **Tile centre to tile centre:** the robot can only turn without touching
  walls in the middle of a tile. So it drives half a tile, turns, then whole
  tiles. The end of a lone wall needs two wraps; a corner needs one.

## Tune in `config.py`

| Setting          | How                                                                       |
| ---------------- | ------------------------------------------------------------------------- |
| `SIDE_BAND_MM`      | How far the side reading wanders while following. Bigger if corners are missed after a wobble |
| `NIB_CONFIRM_READS` | More if it turns at gaps between wall panels                           |
| `NIB_BEFORE_MS`  | From the wall end being seen to the middle of the next tile              |
| `TILE_MS`        | Time to drive from the middle of one tile to the middle of the next      |

## Pass

- Two laps round the lone wall, turning **left** round each end.
- It never touches a wall.

In the simulator, the completed code visited all 10 tiles and wrapped both
ends 16 times in 150 s without touching.

## After

The robot follows the left wall through any maze. It still drives straight over
victims and black tiles.

## Next

[Challenge 5: Victims](../05_victims/README.md)
