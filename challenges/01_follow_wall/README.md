# Challenge 1: Follow a Wall

## Goal

Drive along a wall, staying the same distance from it.

## Test Maze

A straight corridor, 6 tiles long, open at the far end. The robot starts in
the first tile **facing along the corridor (right)**.

```text
+---+---+---+---+---+---+
| S
+---+---+---+---+---+---+
```

Have someone ready to catch the robot at the open end.

## Before

The robot doesn't move.

## Write

**`wall_beside(side)`**, under `# Challenge 1:`

- Return `side < SIDE_TARGET_MM + TILE_MM / 2`. Next to a wall the side reads
  about `SIDE_TARGET_MM`. If the nearest wall is a tile further away (or there
  is none), it reads at least a tile more.

**`follow_wall(side)`**, under `# Challenge 1:`

1. If `wall_beside(side)`, work out an angle:
   `WALL_SIGN * side_pid.update(side - SIDE_TARGET_MM)`.
2. If not, use angle 0 and `side_pid.reset()`.
3. `drive_straight(BASE_SPEED, grid_heading() + angle)`.

## Learn

- **PID:** `side_pid` turns an error (mm off target) into a correction (degrees
  toward or away from the wall).
- Start with P only (`SIDE_KD = 0`, `SIDE_KI = 0`). If the robot weaves, add D.
  If it settles but not at the target, add a little I.
- The robot steers by aiming a few degrees off the maze direction, never more
  than `SIDE_MAX_ANGLE`. It can't swing off course.

## Tune in `config.py`

| Setting          | How                                                                    |
| ---------------- | ---------------------------------------------------------------------- |
| `SIDE_TARGET_MM` | Put the robot in the middle of a tile next to a wall and read `side_mm()` |
| `TILE_MM`        | Measure your maze tiles (rules: 290 ± 15)                              |
| `SIDE_KP`        | Raise until it corrects quickly, lower if it overshoots                |
| `SIDE_KD`        | Raise to stop weaving                                                  |
| `SIDE_KI`        | Only if it settles off target                                          |
| `SIDE_MAX_ANGLE` | Biggest angle allowed off the maze direction                           |
| `BASE_SPEED`     | 40 = 100 mm/s. Tune at 40 first                                        |

## Pass

Start the robot **square, but 40 mm off centre** (toward the right-hand wall).

- Within 2 tiles it settles in the middle of the corridor.
- It drives out of the open end without touching a wall.
- Try 30 mm off toward the left wall as well.

In the simulator, the completed code settles within ±6 mm of the target and
leaves the corridor in 20 s without touching.

## After

The robot follows walls. It runs into the first wall in front of it, which
challenge 2 fixes.

## Next

[Challenge 2: Stop at a Wall](../02_stop_at_walls/README.md)
