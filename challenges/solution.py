"""Competition robot.

Each challenge in the challenges/ folder fills in the places marked
"# Challenge N". Write your code under the marker. A function you haven't
filled in yet does nothing, so the robot works at the level you've reached.

Settings are in config.py. Everything else you use comes from kit.
"""

from kit import *

# Remembered between passes of the main loop
wall_seen = False  # following a wall at SIDE_TARGET_MM since the last turn
far_count = 0  # side readings in a row that jumped a tile further
last_colour = "white"  # floor colour on the last pass
counts = {"red": 0, "green": 0}  # victims found
start_ms = 0  # when the run started


# ---- Wall following ---------------------------------------------------------
def wall_beside(side):
    """True when the wall beside the robot is on this tile, not a tile further."""
    # Challenge 1: is the wall closer than SIDE_TARGET_MM plus half a tile?
    return side < SIDE_TARGET_MM + TILE_MM / 2


def follow_wall(side):
    """One step of driving along the wall."""
    # Challenge 1: hold SIDE_TARGET_MM from the wall
    angle = 0
    if wall_beside(side):
        angle = WALL_SIGN * side_pid.update(side - SIDE_TARGET_MM)
    else:
        side_pid.reset()
    drive_straight(BASE_SPEED, grid_heading() + angle)


# ---- Front walls ------------------------------------------------------------
def front_blocked(front):
    """True when there is a wall at the end of this tile."""
    # Challenge 2: is the wall closer than FRONT_SLOW_MM?
    return front < FRONT_SLOW_MM


def inside_corner():
    """A wall ahead: stop in the middle of the tile, then turn away from it."""
    # Challenge 2: approach to FRONT_STOP_MM and stop
    front_pid.reset()
    target = grid_heading()
    start = ticks_ms()
    while ms_since(start) < FRONT_TIMEOUT_MS:
        error = robot.front_mm() - FRONT_STOP_MM
        if abs(error) <= FRONT_TOLERANCE_MM:
            break
        drive_straight(at_least_min(front_pid.update(error), error), target)
    robot.stop()
    # Challenge 3: turn away from the wall
    turn_away()


def turn_away():
    """Turn away from the side wall. Used at front walls and black tiles."""
    # Challenge 3: turn 90 degrees away from the wall
    turn(-WALL_SIGN * 90)
    side_pid.reset()
    # Challenge 4: forget the wall, so the open side isn't an outside corner
    forget_wall()


# ---- Outside corners --------------------------------------------------------
def side_lost(side):
    """True when the wall being followed suddenly ends."""
    # Challenge 4: was the wall at SIDE_TARGET_MM, and has it jumped a tile further?
    global wall_seen, far_count
    if abs(side - SIDE_TARGET_MM) <= SIDE_BAND_MM:
        wall_seen = True
        far_count = 0
        return False
    if wall_seen and not wall_beside(side):
        far_count += 1
        return far_count >= NIB_CONFIRM_READS
    far_count = 0
    return False


def forget_wall():
    """Wait to see a wall again before the next outside corner."""
    # Challenge 4: forget the wall
    global wall_seen, far_count
    wall_seen = False
    far_count = 0


def outside_corner():
    """The wall has ended: wrap round it, tile centre to tile centre."""
    # Challenge 4: wrap round the end of the wall
    if not drive_for(BASE_SPEED, NIB_BEFORE_MS):
        return
    for _ in range(2):
        turn(WALL_SIGN * 90)
        if front_blocked(robot.front_mm()):
            break
        if not drive_for(BASE_SPEED, TILE_MS):
            break
        if wall_beside(robot.side_mm()):
            break
    side_pid.reset()
    forget_wall()


# ---- Victims ----------------------------------------------------------------
def new_victim(colour):
    """True once, when the robot rolls onto a red or green square."""
    # Challenge 5: has the colour just changed to red or green?
    global last_colour
    new = colour in ("red", "green") and colour != last_colour
    last_colour = colour
    return new


def victim(colour):
    """Count the victim and show it for at least 1 s."""
    # Challenge 5: count it and signal
    counts[colour] += 1
    signal(VICTIM_PAUSE_MS, "VICTIM", colour.upper())
    side_pid.reset()
    # Challenge 7: save the counts
    save_counts()


# ---- Black tiles ------------------------------------------------------------
def black_tile(colour):
    """True when the robot has driven onto a black tile."""
    # Challenge 6: is it black?
    return colour == "black"


def escape_black():
    """Reverse straight off the black tile, then treat it like a wall."""
    # Challenge 6: reverse until clear, then turn away
    target = grid_heading()
    start = ticks_ms()
    clear_since = None
    while ms_since(start) < REVERSE_MAX_MS:
        if on_black():
            clear_since = None
        elif clear_since is None:
            clear_since = ticks_ms()
        elif ms_since(clear_since) >= BLACK_CLEAR_MS:
            break
        drive_straight(-REVERSE_SPEED, target)
    robot.stop()
    turn_away()


# ---- Competition run --------------------------------------------------------
def start_run():
    """Called once before the main loop."""
    # Challenge 7: load the counts and start the clock
    global start_ms
    load_counts()
    start_ms = ticks_ms()


def load_counts():
    """Read the counts saved before a reset."""
    # Challenge 7: read COUNTS_FILE
    try:
        with open(COUNTS_FILE) as f:
            counts["red"], counts["green"] = (int(n) for n in f.read().split())
    except (OSError, ValueError):
        pass


def save_counts():
    """Write the counts to COUNTS_FILE."""
    # Challenge 7: write COUNTS_FILE
    with open(COUNTS_FILE, "w") as f:
        f.write("{} {}".format(counts["red"], counts["green"]))


def run_over(colour):
    """True when it's time to stop."""
    # Challenge 7: out of time, or back on silver?
    seconds = ms_since(start_ms) / 1000
    if seconds >= RUN_TIME_S:
        return True
    return colour == "silver" and seconds >= EXIT_MIN_S


def finish():
    """End of the run: the exit signal and the count report (rules)."""
    # Challenge 7: stop, light on, show the counts
    robot.stop()
    robot.light(True)
    robot.show("EXIT", "RED " + str(counts["red"]), "GREEN " + str(counts["green"]))
    delete_file(COUNTS_FILE)


# ---- Main loop: complete, no need to change ---------------------------------
# status() keeps the OLED showing what the robot is doing and its readings.
def main():
    start_run()
    try:
        while True:
            side = robot.side_mm()
            front = robot.front_mm()
            colour = read_floor()
            if run_over(colour):
                finish()
                break
            if black_tile(colour):
                status("BLACK", side, front, colour)
                escape_black()
                continue
            if new_victim(colour):
                status("VICTIM", side, front, colour)
                victim(colour)
                continue
            if front_blocked(front):
                status("CORNER", side, front, colour)
                inside_corner()
                continue
            if side_lost(side):
                status("NIB", side, front, colour)
                outside_corner()
                continue
            status("FOLLOW", side, front, colour)
            follow_wall(side)
    finally:
        robot.stop()


main()
