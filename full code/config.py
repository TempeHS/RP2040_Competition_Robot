"""Robot tuning. Speeds are -100..100 (x 2.5 = mm/s). Distances are ToF readings (mm).

Every setting is here from the start. Each challenge tunes the ones it uses.
The robot must turn in the middle of a tile (290 mm) to clear the walls, so
measure SIDE_TARGET_MM and FRONT_STOP_MM with the robot placed there.
"""

# Challenge 1: wall following
BASE_SPEED = 40  # 100 mm/s: one 290 mm tile in 2.9 s.
WALL_SIDE = "left"  # Side the side ToF faces: "left" or "right".
SIDE_TARGET_MM = 85  # Side reading with the robot in the middle of a tile.
SIDE_BAND_MM = 40  # Following a wall, the side reads SIDE_TARGET_MM +/- this.
TILE_MM = 290  # Maze tile (rules: 290 +/- 15).
SIDE_KP = 0.3  # Degrees to angle toward the wall per mm of error.
SIDE_KI = 0.0
SIDE_KD = 0.0
SIDE_MAX_ANGLE = 15  # Never angle more than this off the maze direction.
HEADING_KP = 2.0  # Steer per degree off course.

# Challenge 2: front walls, turns and dead ends
FRONT_SLOW_MM = 160  # Closer than this: the wall is at the end of this tile.
FRONT_STOP_MM = 55  # Front reading with the robot in the middle of a tile.
FRONT_TOLERANCE_MM = 10
FRONT_KP = 0.5  # Speed per mm still to go.
FRONT_KD = 0.0
FRONT_TIMEOUT_MS = 3000  # Give up approaching and turn anyway.
TURN_KP = 1.5  # Speed per degree still to turn.
TURN_KD = 0.0
TURN_MAX_SPEED = 60  # 210 deg/s.
TURN_TOLERANCE_DEG = 1
TURN_TIMEOUT_MS = 4000

# Challenge 3: outside corners
NIB_CONFIRM_READS = 2  # Side must read a tile further this many times in a row.
NIB_BEFORE_MS = 1200  # Wall end -> middle of the next tile, then turn.
TILE_MS = 2900  # One tile at BASE_SPEED: middle of a tile to the middle of the next.

# Challenge 4: staying square to the maze
ALIGN_MS = 1000  # Wall length (in time) used to square the gyro up to the wall.
ALIGN_GAIN = 0.3  # Fraction of the gyro error corrected each time.

# Challenge 5: victims
RED_RATIO = 0.45  # R / (R+G+B) at or above this is red.
GREEN_RATIO = 0.45  # G / (R+G+B) at or above this is green.
VICTIM_PAUSE_MS = 1500  # Rules: at least 1 s.

# Challenge 6: black tiles
BLACK_MAX_W = 200  # White count at or below this is black.
REVERSE_SPEED = 40
BLACK_CLEAR_MS = 1000  # Keep reversing after black: back to the last tile's middle.
REVERSE_MAX_MS = 5000  # Give up reversing.

# Challenge 7: competition run
SILVER_MIN_W = 10000  # White count at or above this is silver.
RUN_TIME_S = 230  # Stop and report before the 240 s limit.
EXIT_MIN_S = 60  # Ignore the silver start tile for this long.
