# Challenge 2: Stop at a Wall

## Goal

When there's a wall ahead, slow down and stop in the middle of the tile, without
touching the wall.

## Test Maze

A corridor closed at the far end. The robot starts in `S` **facing right**.

```text
+---+---+---+---+
| S             |
+---+---+---+---+
```

## Before

The robot follows the wall and drives straight into the end wall.

## Write

**`front_blocked(front)`**, under `# Challenge 2:`

- Return `front < FRONT_SLOW_MM`.

**`inside_corner()`**, under `# Challenge 2:`

1. `front_pid.reset()`. Remember `target = grid_heading()` and
   `start = ticks_ms()`.
2. Loop while `ms_since(start) < FRONT_TIMEOUT_MS`:
   - `error = robot.front_mm() - FRONT_STOP_MM`
   - Stop looping when `abs(error) <= FRONT_TOLERANCE_MM`.
   - `drive_straight(at_least_min(front_pid.update(error), error), target)`
3. `robot.stop()`

## Learn

- **A PID for speed:** the further from `FRONT_STOP_MM`, the faster. As the gap
  closes, the robot slows down.
- **Minimum speed:** below 20 the wheels don't move. A PID asking for 5 would
  stall the robot short of the stop point, so `at_least_min()` keeps the speed
  at 20 or more.
- **Hold the line:** `drive_straight()` toward `target` keeps the robot square
  while it slows down.

## Tune in `config.py`

| Setting              | How                                                                  |
| -------------------- | -------------------------------------------------------------------- |
| `FRONT_STOP_MM`      | Put the robot in the middle of the last tile, facing the wall, and read `front_mm()` |
| `FRONT_SLOW_MM`      | When to start slowing. About `FRONT_STOP_MM` + 100                   |
| `FRONT_KP`           | Higher arrives faster; too high and it overshoots into the wall      |
| `FRONT_TOLERANCE_MM` | How close counts as arrived                                          |
| `FRONT_TIMEOUT_MS`   | Gives up if it can't get there (for example, if `FRONT_STOP_MM` is too small) |

## Pass

- The robot slows down and stops in the middle of the last tile.
- It never touches the wall.
- It stays stopped. The OLED shows `CORNER`.

If it creeps for about 3 s and then stops short, it can't reach `FRONT_STOP_MM`:
raise it.

## After

The robot stops at walls. It doesn't turn yet, which challenge 3 adds.

## Next

[Challenge 3: Turn at a Wall](../03_turn_at_walls/README.md)
