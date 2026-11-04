# Challenge 0: Set Up

## Goal

Get the starter code onto the robot and check everything works before you
write any code.

## Do

1. Copy [main.py](main.py) from this folder to `robot/main.py`.
2. Upload the whole `robot/` folder with MicroPico.
3. Put the robot in the middle of any tile, square to the walls.
4. Press reset and keep the robot still for a second.

## Pass

- The OLED shows `GYRO KEEP STILL`, then `FOLLOW` and the readings.
- The robot stays still. Every function is empty, so it doesn't do anything yet.

## Read the Code

Open `robot/main.py` and find:

- **The main loop** at the bottom. It's complete: it calls every check and
  action in order. You never need to change it.
- **The functions,** each with a docstring and `# Challenge N:` comments. Those
  comments are where your code goes.
- **`from kit import *`** at the top. It gives you everything else, ready to
  use: the `robot`, the gyro `heading`, `side_pid` and `front_pid`, every
  setting in `config.py` by name (`SIDE_TARGET_MM`, ...), and the building
  blocks (`turn()`, `drive_for()`, ...). See the list in the
  [challenges README](../README.md).
- **The remembered values** (`wall_seen`, `counts`, ...) under it.

Then open `robot/config.py`. Every setting the challenges use is already there,
grouped by challenge.

## Next

[Challenge 1: Follow a Wall](../01_follow_wall/README.md)
