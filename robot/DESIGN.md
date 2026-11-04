# Challenge Design

Students build one competition robot over 7 challenges. All their code goes in
`main.py`, and they **fill in marked places**. They never paste lines between
existing code or delete anything. Each challenge passed makes the robot clearly
better at the maze. After challenge 7 it does everything in the Intermediate
Rescue Maze rules that this hardware can do. Then students refine it however
they like.

## What Students Get

| File                 | Owner    | During the challenges                                                      |
| -------------------- | -------- | -------------------------------------------------------------------------- |
| `lib/hardware.py`    | Platform | **Hardware settings,** baked into the firmware. Never changes              |
| `lib/` (the rest)    | Platform | Drivers and tested building blocks, in the firmware. Never changes         |
| `lib/kit.py`         | Platform | Sets up the robot, gyro and PIDs from `config.py`, so `main.py` doesn't have to |
| `config.py`          | Student  | **Tuning settings.** Every setting is there from day 1. Values only        |
| `main.py`            | Student  | **Only code.** Starts as `challenges/00_starter/main.py`                   |

There are exactly two settings files, one for the hardware and one for tuning,
and both are the same for every challenge. `main.py` has no setup and no
settings. Its first line is `from kit import *`, which gives it the robot, the
gyro, the PIDs, every tuning value by name (`SIDE_TARGET_MM`, not
`config.SIDE_TARGET_MM`) and the building blocks.

### The Starter `main.py`

- **The main loop is complete** and never needs editing. It already calls every
  check and action in priority order.
- **Every function the challenges need is already there,** with a docstring and
  a one-line `# Challenge N:` marker. An empty function does nothing: checks
  answer "no" and actions don't move. So the robot only does what the student
  has finished. The instructions are in each challenge's README, not in the
  code.
- **The remembered values** (`wall_seen`, `far_count`, `last_colour`,
  `counts`, `start_ms`) are at the top.
- Students write their code **under the marker**, in the function's own space.
  Where a function has markers for two challenges (`follow_wall`, `turn_away`,
  `victim`), they come one after the other.

```python
while True:
    side = robot.side_mm()
    front = robot.front_mm()
    colour = read_floor()
    if run_over(colour):  # Challenge 7
        finish()
        break
    if black_tile(colour):  # Challenge 6
        escape_black()
        continue
    if new_victim(colour):  # Challenge 5
        victim(colour)
        continue
    if front_blocked(front):  # Challenge 2
        inside_corner()
        continue
    if side_lost(side):  # Challenge 4
        outside_corner()
        continue
    follow_wall(side)  # Challenge 1
```

**Checks** (`front_blocked`, `side_lost`, `new_victim`, ...) are questions that
answer at once. **Actions** (`inside_corner`, `outside_corner`, ...) run until
they are finished. While one runs the robot is "in" that state, so no state
variable is needed. Longer drives in an action use `drive_for()`, which stops if
the floor changes to black, red or green, so the main loop doesn't drive past a
black tile or a victim. The short approach to a front wall in `inside_corner()`
doesn't look at the floor: challenge 2 is only about walls.

### What `from kit import *` Gives

| Name                                | What it is                                                                     |
| ----------------------------------- | ------------------------------------------------------------------------------ |
| `SIDE_TARGET_MM`, `BASE_SPEED`, ... | Every setting in `config.py`                                                   |
| `robot`                             | `drive(l, r)`, `stop()`, `front_mm()`, `side_mm()`, `show(...)`, `light(on)`   |
| `heading`                           | The gyro: `heading.angle` (degrees, clockwise +). Kept square to the walls automatically |
| `side_pid`, `front_pid`             | PIDs made from the settings: `update(error)`, `reset()`                        |
| `turn(degrees)`                     | Gyro turn. Multiples of 90 land square on the maze                             |
| `drive_straight(speed, target)`     | One step of driving toward heading `target`. Negative speed reverses           |
| `drive_for(speed, ms)`              | Drive straight for `ms`. False if it stopped early for the floor               |
| `grid_heading()`                    | The maze direction the robot is nearest to                                     |
| `read_floor()`, `on_black()`        | Floor colour: `"white"`, `"black"`, `"silver"`, `"red"` or `"green"`           |
| `floor_alert(colour)`               | True when the floor changes from `colour` to black, red or green               |
| `at_least_min(speed, error)`        | Keeps a speed at or above `MIN_SPEED`, so the robot can't stall short          |
| `signal(ms, *lines)`                | Stop and flash the OLED and LED                                                |
| `WALL_SIGN`                         | Makes "toward the wall" the right turn direction                               |
| `ticks_ms()`, `ms_since(start)`     | The clock, and milliseconds since `start`                                      |
| `COUNTS_FILE`, `delete_file(name)`  | The counts file, and deleting a file                                           |

### Moving Tile to Tile

Maze tiles are 290 mm. The 120 × 200 mm body can only turn on the spot without
touching a wall if it is within about 28 mm of a tile centre. Everything is
built around that:

- `SIDE_TARGET_MM` and `FRONT_STOP_MM` are the readings with the robot in the
  **middle of a tile**. Measure them by placing it there.
- The robot follows the wall along the **maze direction** (`grid_heading`),
  angled at most `SIDE_MAX_ANGLE` toward or away from the wall.
- Turns land on multiples of 90. Outside corners move a whole tile at a time.

## Challenge 0: Set Up

**Do:** put `challenges/00_starter/main.py` on the robot as `main.py` and upload the `robot/`
folder. Place the robot square in a tile and power it up.

**Pass:** the OLED shows `GYRO KEEP STILL`, then `FOLLOW` and the readings, and
the robot stays still. Every function
is empty, so it doesn't do anything yet.

## Challenge 1: Follow a Wall

**Arena:** a straight corridor, 6 tiles, open at the far end.

```text
+---+---+---+---+---+---+
| S
+---+---+---+---+---+---+
```

**Before:** the robot doesn't move.

**Fill in:** `follow_wall(side)`, Challenge 1.

**Use:** `side_pid`, `WALL_SIGN`, `grid_heading()`, `drive_straight()`.

**Learn:** a PID turns an error (mm off target) into a correction (an angle).
Start with P only. Add D if it weaves, and I if it settles off target.

**Tune:** `SIDE_TARGET_MM` (measure: robot in the middle of a tile), `SIDE_KP`,
`SIDE_KD`, `SIDE_KI`, `SIDE_MAX_ANGLE`, `BASE_SPEED`.

**Pass:** start square but 40 mm off centre. Within 2 tiles the robot settles
in the middle of the corridor and drives out of the end without touching a wall.

**After:** the robot drives along walls. It runs into the first wall ahead.

## Challenge 2: Stop at a Wall

**Arena:** a corridor closed at the far end.

```text
+---+---+---+---+
| S             |
+---+---+---+---+
```

**Before:** the robot drives into the end wall.

**Fill in:**

- `front_blocked(front)`, Challenge 2: return whether `front < FRONT_SLOW_MM`.
- `inside_corner()`, Challenge 2: approach to `FRONT_STOP_MM` with `front_pid`,
  holding the maze direction, then stop.

**Use:** `front_pid`, `at_least_min()`, `drive_straight()`.

**Learn:** a second PID, for speed instead of steering. Why a minimum speed is
needed: below 20 the wheels don't move, so a PID that asks for less stalls
short.

**Tune:** `FRONT_STOP_MM` (measure: robot in the middle of a tile facing a wall),
`FRONT_SLOW_MM`, `FRONT_KP`, `FRONT_TOLERANCE_MM`, `FRONT_TIMEOUT_MS`.

**Pass:** the robot slows down and stops in the middle of the last tile without
touching the wall, and stays stopped.

**After:** the robot stops at walls but doesn't turn.

## Challenge 3: Turn at a Wall

**Arena:** two inside corners, then a dead end.

```text
+---+---+---+---+
| S             |
+---+---+---+   +
            |   |
+---+---+---+   +
|               |
+---+---+---+---+
```

**Before:** the robot stops at the first wall and stays there.

**Fill in:**

- `turn_away()`, Challenge 3: turn 90° away from the wall and reset `side_pid`.
- `inside_corner()`, Challenge 3: call `turn_away()` after stopping.

**Use:** `turn()`, `WALL_SIGN`.

**Learn:** turning by gyro, landing square on the maze. Dead ends need **no
extra code**: after turning, the main loop sees a wall ahead again, stops and
turns again. Two 90° turns make the 180°.

**Tune:** `TURN_KP`, `TURN_TOLERANCE_DEG`, `TURN_MAX_SPEED`, `TURN_TIMEOUT_MS`.

**Pass:** the robot goes round both corners and turns round at the dead end
without touching. Every turn lines up with the tile edges by eye.

**After:** the robot drives round any maze that only has inside corners and
dead ends. Where the wall on its side ends, it drives straight on.

## Challenge 4: Outside Corners

**Arena:** a lone wall in a box. Following its left side, the robot must
wrap round both ends.

```text
+---+---+---+---+---+
|                   |
+   +---+---+---+   +
| S                 |
+---+---+---+---+---+
```

**Before:** at the end of the lone wall the robot drives straight on to the
outer wall and turns right. It goes round the outside of the box and never
follows the other side of the lone wall.

**Fill in:**

- `side_lost(side)`, Challenge 4: True when the wall being followed (reading
  `SIDE_TARGET_MM` ± `SIDE_BAND_MM`) suddenly reads a tile or more further,
  `NIB_CONFIRM_READS` times in a row.
- `forget_wall()`, Challenge 4: clear `wall_seen` and `far_count`.
- `outside_corner()`, Challenge 4: half a tile on, then up to two "turn toward
  the wall, drive a tile" steps.
- `turn_away()`, Challenge 4: call `forget_wall()` after turning.

**Use:** `drive_for()`, `turn()`, `front_blocked()`, `wall_beside()`, the
remembered values `wall_seen` and `far_count`.

**Learn:** detecting a jump relative to the followed distance rather than a
fixed threshold. Debouncing (one odd reading isn't a corner). Remembering values
between passes with `global`. Why the open side straight after a turn must not
count as an outside corner.

**Tune:** `SIDE_BAND_MM`, `NIB_CONFIRM_READS`, `NIB_BEFORE_MS` and `TILE_MS` (time
them: middle of one tile to the middle of the next at `BASE_SPEED`).

**Pass:** two laps round the lone wall, turning left round each end, without
touching.

**After:** the robot follows the left wall through any maze. On long runs it
starts to drift off square.

## Challenge 5: Victims

**Arena:** the challenge 4 box with a red square on one side of the wall and a
green one on the other.

```text
+---+---+---+---+---+
|         R         |
+   +---+---+---+   +
| S           G     |
+---+---+---+---+---+
```

**Before:** the robot drives straight over the victims.

**Fill in:**

- `new_victim(colour)`, Challenge 5: True when the colour changes to red or
  green.
- `victim(colour)`, Challenge 5: count it, `signal()` for `VICTIM_PAUSE_MS`,
  reset `side_pid`.

**Use:** `floor_colour()`, `signal()`, `counts`, `last_colour`.

**Learn:** reacting to a _change_ (an edge), not to a state, so one square
counts once. Measuring colour ratios rather than raw values. Rules: stop at
least 1 s with a visible signal.

**Tune:** `RED_RATIO`, `GREEN_RATIO` (put the robot on each tile and read the
colour values), `VICTIM_PAUSE_MS`.

**Pass:** on every pass the robot stops on each square for at least 1 s and
flashes the right colour. It never stops on white floor.

**After:** the robot scores victims (10 green, 25 red). It still drives over
black tiles.

## Challenge 6: Black Tiles

**Arena:** the challenge 3 arena with a black tile in the last corridor.

```text
+---+---+---+---+
| S             |
+---+---+---+   +
            |   |
+---+---+---+   +
|     B         |
+---+---+---+---+
```

**Before:** the robot drives over the black tile. In a competition that's a
Lack of Progress.

**Fill in:**

- `black_tile(colour)`, Challenge 6: return whether `colour` is black.
- `escape_black()`, Challenge 6: reverse straight until off black for
  `BLACK_CLEAR_MS`, then `turn_away()`.

**Use:** `drive_straight()` with a negative speed, `on_black()`, `turn_away()`.

**Learn:** rules shape the code. The robot must not turn while on black, so it
reverses straight first. Treating a black tile like a wall reuses
`turn_away()`, including the dead-end behaviour.

**Tune:** `BLACK_MAX_W` (read the black tile), `REVERSE_SPEED`, `BLACK_CLEAR_MS`
(back to the middle of the last tile).

**Pass:** the robot backs straight off the black tile, never turns on it, and
carries on. In the simulation: no turning on black in any run.

**After:** the robot handles everything on the maze floor. It never stops.

## Challenge 7: Competition Run

**Arena:** a full maze with victims, a black tile and the silver start tile.

```text
+---+---+---+---+---+---+
| S                   G |
+   +---+   +   +---+   +
|   |           | B     |
+   +---+---+---+---+   +
|         R             |
+---+---+---+---+---+---+
```

**Before:** the robot never stops and doesn't report anything.

**Fill in:**

- `start_run()`, Challenge 7: `load_counts()` and set `start_ms`.
- `load_counts()`, `save_counts()`, Challenge 7: read and write `COUNTS_FILE`.
- `victim(colour)`, Challenge 7: `save_counts()`.
- `run_over(colour)`, Challenge 7: True after `RUN_TIME_S`, or on silver after
  `EXIT_MIN_S`.
- `finish()`, Challenge 7: stop, light on (steady), show the counts, delete
  `COUNTS_FILE`.

**Learn:** files keep data through a reset. Planning for the rules: the run
lasts 240 s, and a Lack of Progress reset can wipe variables. The exit signal
must differ from the victim signal.

**Tune:** `SILVER_MIN_W` (read the silver tile), `RUN_TIME_S`, `EXIT_MIN_S`
(longer than a lap of your maze).

**Pass:** a full 4-minute run. The robot stops on silver and shows `EXIT` with
the correct counts. Press reset in the middle of a run: the counts come back.

**After:** the robot scores victims, the exit bonus (25) and the count bonus
(25 + 25).

## Progress

Each stage below is the starter plus the challenges up to that point, run
unchanged in the simulator against every arena. Each stage keeps everything the
earlier ones could do.

| Stage | Corridor        | Corners + dead end     | Lone wall          | Victims         | Black          | Full maze          |
| ----- | --------------- | ---------------------- | ------------------ | --------------- | -------------- | ------------------ |
| 0     | Still           | Still                  | Still              | Still           | Still          | Still              |
| 1     | **Out the end** | Hits first wall        | Hits far wall      | Hits a wall     | Hits a wall    | Hits a wall        |
| 2     | Out the end     | **Stops at first wall** | Stops at far wall | Stops at a wall | Stops at a wall | Stops at a wall |
| 3     | Out the end     | **Round + turns back** | Round the outside  | Drives over     | Drives over    | 14/18 tiles        |
| 4     | **Wraps the end** | Round + turns back   | **Wraps the wall** | Drives over     | Drives over    | 14/18 tiles        |
| 5     | Wraps the end   | Round + turns back     | Wraps the wall     | **2/2 victims** | Drives over    | 2/2 victims        |
| 6     | Wraps the end   | Round + turns back     | Wraps the wall     | 2/2 victims     | **Backs off**  | 2/2 victims        |
| 7     | Wraps the end   | Round + turns back     | Wraps the wall     | 2/2 victims     | Backs off      | **EXIT, counts**   |

From stage 3 on, no run touched a wall, and no run ever turned on black.

## After the Challenges: Refine

Students now own a complete robot. Ideas, roughly from easy to hard:

- **Faster:** raise `BASE_SPEED` and retune. Each tile at 60 is 1.9 s instead
  of 2.9 s.
- **Square up on front walls:** before turning in `inside_corner()`, use the
  front wall the way `heading.align()` uses the side wall.
- **Smarter outside corners:** use the side reading to see where the wall ends
  instead of fixed times.
- **Explore before leaving:** only stop on silver once every reachable tile has
  been visited, or once enough victims have been found for the count bonus.
- **Floating tiles:** a wall follower can't reach walls that aren't joined to
  the outside wall. Keep a map of tiles and walls, and use a search such as
  Trémaux's algorithm.
- **Rescue kits:** add a dropper and call it in `victim()` for red (+10 each).

## Teacher Notes

- `challenges/solution.py` is the full solution (`robot/main.py` is the
  student's own copy). `challenges/` has a folder per
  challenge with a README (test maze, what to write, pass test) and the
  completed `main.py`. `python3 challenges/make_challenges.py` regenerates
  every challenge's `main.py` from it, by removing the code under each
  `# Challenge N:` marker above that challenge.
  Edit the solution, then rerun it, so the folders can't drift apart. Each
  challenge only adds lines to the one before.
- `config.py` and `lib/hardware.py` are the same for every challenge.
- **Simulation** (not in the repo): runs `main.py` unchanged in ASCII mazes of
  290 mm tiles. It models a 120 × 200 mm body that walls stop, wheels that stall
  below 20 with a 50 ms lag and up to 3 % mismatch, gyro bias and noise, and ToF
  noise. Sensor positions assumed: front ToF 90 mm ahead of the centre, side ToF
  at the body edge, colour sensor 40 mm ahead of the centre.
- **On the real robot:** measure `SIDE_TARGET_MM` and `FRONT_STOP_MM` with the
  robot in the middle of a tile, and time `NIB_BEFORE_MS` and `TILE_MS` on the
  maze before challenge 4.
- **Not covered:** rescue kits (no dropper), and floating tiles (needs mapping,
  see refine ideas).
