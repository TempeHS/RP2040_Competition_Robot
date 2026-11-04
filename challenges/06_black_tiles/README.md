# Challenge 6: Black Tiles

## Goal

Back straight off a black tile without turning on it, then treat it like a
wall.

## Test Maze

The challenge 3 maze with a black tile in the last corridor. The robot starts
in `S` **facing right**.

```text
+---+---+---+---+
| S             |
+---+---+---+   +
            |   |
+---+---+---+   +
|     B         |
+---+---+---+---+
```

## Before

The robot drives over the black tile. In a competition that's a Lack of
Progress.

## Write

**`black_tile(colour)`**, under `# Challenge 6:`

- Return `colour == "black"`.

**`escape_black()`**, under `# Challenge 6:`

1. Remember `target = grid_heading()` and `start = ticks_ms()`.
2. Loop until `REVERSE_MAX_MS`:
   - If `on_black()`, the black isn't cleared yet (`clear_since = None`).
   - Otherwise start `clear_since`, and stop looping once `BLACK_CLEAR_MS`
     has passed.
   - `drive_straight(-REVERSE_SPEED, target)`.
3. `robot.stop()` and `turn_away()`.

## Learn

- **Rules shape the code:** the robot must not turn while on black, so it
  reverses straight, holding its heading, until it's clear.
- **Reuse:** a black tile is treated like a wall, so `turn_away()` does the rest,
  including turning round if that way is blocked too.
- **Why keep reversing:** `BLACK_CLEAR_MS` takes the robot back to the middle of
  the last tile, where it can turn without touching walls.

## Tune in `config.py`

| Setting          | How                                                         |
| ---------------- | ----------------------------------------------------------- |
| `BLACK_MAX_W`    | Read `robot.colour()` on black and white. Set between the two w values |
| `REVERSE_SPEED`  | 40 is steady                                                |
| `BLACK_CLEAR_MS` | Until the robot is back in the middle of the last tile      |
| `REVERSE_MAX_MS` | Safety limit                                                |

## Pass

- The robot backs straight off the black tile and never turns while on it.
- It turns away and carries on.
- It never touches a wall.

In the simulator, no run of the completed code ever turned on black.

## After

The robot handles everything on the maze floor. It never stops, and it doesn't
report anything.

## Next

[Challenge 7: Competition Run](../07_competition_run/README.md)
