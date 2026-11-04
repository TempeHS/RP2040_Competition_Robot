# Challenge 5: Victims

## Goal

Stop on each red or green victim for at least 1 second, flash a signal, and
count it.

## Test Maze

The challenge 4 box, with a red victim above the lone wall and a green one
below it. The robot starts in `S` **facing right**.

```text
+---+---+---+---+---+
|         R         |
+   +---+---+---+   +
| S           G     |
+---+---+---+---+---+
```

Stick each 50 mm square in the middle of its tile.

## Before

The robot drives straight over the victims.

## Write

**`new_victim(colour)`**, under `# Challenge 5:` (uses `global last_colour`)

- `new = colour in ("red", "green") and colour != last_colour`
- Always set `last_colour = colour`, then return `new`.

**`victim(colour)`**, under `# Challenge 5:`

1. `counts[colour] += 1`
2. `signal(VICTIM_PAUSE_MS, "VICTIM", colour.upper())`
3. `side_pid.reset()`

## Learn

- **Edges, not states:** react when the colour _changes_ to red, not every time
  it _is_ red. Otherwise one square counts many times.
- **Colour ratios:** `r / (r + g + b)` stays about the same in brighter or
  darker light. Raw values don't.
- **Rules:** stop on the victim's tile for at least 1 s with a clear visible
  signal. The OLED and LED flash.
- **Nothing is missed:** if the robot is in the middle of a corner or approach,
  `drive_for()` and `floor_alert()` stop it on the square, so the main loop
  sees it.

## Tune in `config.py`

| Setting           | How                                                                   |
| ----------------- | --------------------------------------------------------------------- |
| `RED_RATIO`       | Read `robot.colour()` on red, white, green and silver. Set between red's r ratio and the next highest |
| `GREEN_RATIO`     | The same for g                                                        |
| `VICTIM_PAUSE_MS` | At least 1000. 1500 is safe                                           |

## Pass

- On every lap the robot stops on each square for at least 1 s, flashes, and
  shows the right colour.
- It never stops on plain floor.

In the simulator, the completed code found both victims on every lap without
touching a wall.

## After

The robot scores victims: 10 for green, 25 for red. It still drives over
black tiles.

## Next

[Challenge 6: Black Tiles](../06_black_tiles/README.md)
