# Challenge 3: Turn at a Wall

## Goal

After stopping at a wall, turn 90° away from the side wall and carry on. Dead
ends work without any extra code.

## Test Maze

Two corners, then a dead end. The robot starts in `S` **facing right**.

```text
+---+---+---+---+
| S             |
+---+---+---+   +
            |   |
+---+---+---+   +
|               |
+---+---+---+---+
```

The robot goes right, turns down, turns left, reaches the dead end at the bottom
left, and turns round.

## Before

The robot stops at the first wall and stays there.

## Write

**`turn_away()`**, under `# Challenge 3:`

- `turn(-WALL_SIGN * 90)`, then `side_pid.reset()`.

**`inside_corner()`**, under `# Challenge 3:` (after `robot.stop()`)

- `turn_away()`

## Learn

- **Which way:** `WALL_SIGN` turns "toward the wall" into the right direction,
  so `-WALL_SIGN * 90` is 90° _away_ from it.
- **Turns land square:** `turn()` lands on multiples of 90°, so small errors
  don't add up from turn to turn.
- **Dead ends need no code:** after turning, the main loop runs again. In a dead
  end there's still a wall ahead, so `front_blocked()` is true, and it stops and
  turns again. Two 90° turns make the 180°.
- **Reset the PID:** after a turn the side wall is a different wall, so the old
  `side_pid` memory is wrong.

## Tune in `config.py`

| Setting              | How                                                         |
| -------------------- | ----------------------------------------------------------- |
| `TURN_KP`            | Higher turns faster; too high and it overshoots             |
| `TURN_TOLERANCE_DEG` | How close counts as done. Turns stopping short: lower it    |
| `TURN_MAX_SPEED`     | Top turning speed                                            |
| `TURN_TIMEOUT_MS`    | Gives up a turn after this long                             |

## Pass

- The robot goes round both corners and turns round at the dead end.
- It never touches a wall.
- Every turn lines up with the tile edges, by eye.

## After

The robot drives round any maze that only has inside corners and dead ends.
Where the wall on its side ends, it drives straight on, which challenge 4 fixes.

## Next

[Challenge 4: Outside Corners](../04_outside_corners/README.md)
