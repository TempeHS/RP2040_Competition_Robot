# Challenge 7: Competition Run

## Goal

A full 4-minute competition run. Return to the start tile, show the exit
signal and report the victim counts. Keep the counts through a Lack of
Progress reset.

## Test Maze

The full competition maze. The robot starts in `S` **facing right**.

```text
+---+---+---+---+---+---+
| S                   G |
+   +---+   +   +---+   +
|   |           | B     |
+   +---+---+---+---+   +
|         R             |
+---+---+---+---+---+---+
```

Also try this smaller maze. The robot starts in `S` facing right.

```text
+---+---+---+---+
| S       R     |
+   +---+---+   +
|   |       |   |
+   +   +---+   +
|       | B   G |
+---+---+---+---+
```

## Before

The robot never stops and doesn't report anything. A reset loses the counts.

## Write

**`start_run()`**, under `# Challenge 7:` (uses `global start_ms`)

- `load_counts()`, then `start_ms = ticks_ms()`.

**`load_counts()`**, under `# Challenge 7:`

- Open `COUNTS_FILE`, read `"red green"` into `counts`. If anything goes wrong
  (`OSError`, `ValueError`), keep 0 0.

**`save_counts()`**, under `# Challenge 7:`

- Write `"{} {}".format(counts["red"], counts["green"])` to `COUNTS_FILE`.

**`victim(colour)`**, under `# Challenge 7:`

- `save_counts()`.

**`run_over(colour)`**, under `# Challenge 7:`

- Work out the seconds: `ms_since(start_ms) / 1000`. True after `RUN_TIME_S`, or on silver
  after `EXIT_MIN_S`.

**`finish()`**, under `# Challenge 7:`

- `robot.stop()`, `robot.light(True)`.
- Show `EXIT`, `RED n` and `GREEN n`.
- `delete_file(COUNTS_FILE)`.

## Learn

- **Files survive a reset:** variables don't. After a Lack of Progress the
  robot is reset and returned to a checkpoint, and `load_counts()` brings the
  counts back.
- **Plan for the rules:**
  - The run lasts 240 s, so stop at 230.
  - The robot starts on silver, so ignore it for the first `EXIT_MIN_S`.
  - The exit signal (steady) must differ from the victim signal (flashing).
- **Scoring:**
  - Exit bonus: 25.
  - Count bonus: 25 + 25, for reporting the red and green counts.

## Tune in `config.py`

| Setting        | How                                                     |
| -------------- | ------------------------------------------------------- |
| `SILVER_MIN_W` | Read `robot.colour()` on silver and white. Set between the two w values |
| `RUN_TIME_S`   | 230 leaves time to stop before 240                      |
| `EXIT_MIN_S`   | Longer than one lap of the maze, so it explores first   |

## Pass

- **Full run:** the robot explores, returns to silver after `EXIT_MIN_S`,
  stops, lights up and shows `EXIT` with the counts.
- **Reset test:** after it finds a victim, press reset and let it finish. The
  counts on the `EXIT` screen include the victim found before the reset.
- **Clean start:** after `EXIT`, run again. The next `EXIT` only counts that run.

In the simulator, the completed code ended with `EXIT RED 2 GREEN 2` on the big
maze and `EXIT RED 2 GREEN 1` on the small one. It never touched a wall or
turned on black.

## After

The robot does everything in the Intermediate rules that this hardware can:

- Victims (10 or 25 each).
- Black tiles.
- The exit bonus (25).
- The count bonus (25 + 25).

## Refine

Your robot works. Now make it better:

- **Faster:** raise `BASE_SPEED` and retune.
- **Count each victim once:** a victim passed twice is counted twice. Remember
  which tiles have been counted.
- **Square up on front walls:** before turning, use the front wall to check
  the gyro, as `heading.align()` does with the side wall.
- **Smarter outside corners:** use the side reading to see where the wall ends,
  instead of fixed times.
- **Explore before leaving:** only stop on silver once enough victims have been
  found.
- **Floating tiles:** a wall follower can't reach walls that aren't joined to
  the outside wall. Keep a map and search it (look up Trémaux's algorithm).
