# Challenges

Work through these in order. Each folder has a `README.md` with the test maze
and what to do, and a `main.py` with the completed code for that challenge.

| Folder                                             | Challenge               | Adds                              |
| -------------------------------------------------- | ----------------------- | --------------------------------- |
| [00_starter](00_starter/README.md)                 | Set up                  | The starter `main.py`             |
| [01_follow_wall](01_follow_wall/README.md)         | Follow a wall           | Side PID steering                 |
| [02_stop_at_walls](02_stop_at_walls/README.md)     | Stop at a wall          | Slow down and stop mid-tile       |
| [03_turn_at_walls](03_turn_at_walls/README.md)     | Turn at a wall          | Turn away (dead ends come free)   |
| [04_outside_corners](04_outside_corners/README.md) | Outside corners         | Wrap round the end of a wall      |
| [05_victims](05_victims/README.md)                 | Victims                 | Stop, signal, count               |
| [06_black_tiles](06_black_tiles/README.md)         | Black tiles             | Reverse off, turn away            |
| [07_competition_run](07_competition_run/README.md) | Competition run         | Timer, exit, saved counts         |

## How It Works

- Your code goes in `robot/main.py`. Start with
  [00_starter/main.py](00_starter/main.py).
- Each challenge says which functions to fill in. Write your code **under** the
  `# Challenge N:` comment. Don't change code that's already there.
- `main.py` is only code. There are two settings files:
  - `robot/config.py` is **yours**. It holds every tuning value from day 1,
    grouped by challenge. You only change the values, and `main.py` uses them
    by name (`SIDE_TARGET_MM`).
  - `lib/hardware.py` is built into the firmware: pins, servo trim and the
    minimum speed. You never change it.
- Stuck? Each folder's `main.py` is the robot after that challenge. Compare it
  with yours, or copy it to `robot/main.py` to see it work.
- Upload the `robot/` folder, put the robot in the start tile, and press reset.
  Keep it still while the OLED shows `GYRO KEEP STILL`.

## Reading the OLED

While the robot runs, the OLED always shows what it is doing and what it
measures. The same lines print in the MicroPico terminal.

```text
FOLLOW   state: FOLLOW, CORNER, NIB, VICTIM or BLACK
S 85     side distance (mm)
F 812    front distance (mm)
H 359    heading, 0-359 (clockwise +, 0 = start direction)
T 0      heading it is steering toward, 0-359
white    floor colour
```

- **Veers off while `H` follows `T`:** the steering is doing what the code asks.
  Look at `S`: is it near `SIDE_TARGET_MM`?
- **`H` changes while the robot is still:** the gyro was moved during
  `GYRO KEEP STILL`. Press reset and keep it still.

Victim counts only appear at the very end of challenge 7, on the `EXIT` screen.

## What `from kit import *` Gives You

| Name                                | What it is                                                                     |
| ----------------------------------- | ------------------------------------------------------------------------------ |
| `SIDE_TARGET_MM`, `BASE_SPEED`, ... | Every setting in `config.py`                                                   |
| `robot`                             | `drive(l, r)`, `stop()`, `front_mm()`, `side_mm()`, `show(...)`, `light(on)`   |
| `heading`                           | The gyro: `heading.angle` (degrees, clockwise +). Kept square to the walls automatically |
| `side_pid`, `front_pid`             | PIDs made from your settings: `update(error)`, `reset()`                       |
| `turn(degrees)`                     | Gyro turn. Multiples of 90 land square on the maze                             |
| `drive_straight(speed, target)`     | One step of driving toward heading `target`. Negative speed reverses           |
| `drive_for(speed, ms)`              | Drive straight for `ms`. False if it stopped early for the floor               |
| `grid_heading()`                    | The maze direction the robot is nearest to                                     |
| `read_floor()`, `on_black()`        | Floor colour: `"white"`, `"black"`, `"silver"`, `"red"` or `"green"`           |
| `floor_alert(colour)`               | True when the floor changes from `colour` to black, red or green               |
| `at_least_min(speed, error)`        | Keeps a speed at or above the minimum the wheels need                          |
| `signal(ms, *lines)`                | Stop and flash the OLED and LED                                                |
| `WALL_SIGN`                         | Makes "toward the wall" the right turn direction                               |
| `ticks_ms()`, `ms_since(start)`     | The clock, and milliseconds since `start`                                      |
| `COUNTS_FILE`, `delete_file(name)`  | The counts file, and deleting a file                                           |

## Building a Maze

```text
+---+---+---+
| S       R |
+   +---+   +
|       | B |
+---+---+---+
```

| Symbol      | Meaning                                                                 |
| ----------- | ----------------------------------------------------------------------- |
| One square  | A 290 mm floor tile                                                     |
| `---`, `\|` | A wall along that tile edge (150-300 mm high)                          |
| gap         | No wall: open                                                           |
| `S`         | Start: silver tile. Robot in the middle, square to the walls           |
| `R`, `G`    | Red or green 50 mm square stuck in the middle of the tile (a victim)   |
| `B`         | Black tile                                                              |

The robot follows the wall on its **left** (`WALL_SIDE = "left"`). Each README
says which way it faces at the start.
