"""Everything main.py needs, set up and ready: `from kit import *`.

The tuning values come from config.py and the hardware settings from
hardware.py. The robot, gyro heading and PIDs are made here, so main.py only
holds the robot's behaviour.
"""

import os
from time import ticks_ms, ticks_diff

from config import *  # noqa: F401,F403  (every tuning value, by name)
import control
from control import PID, WALL_SIGN, at_least_min, floor_colour  # noqa: F401
from robot import Robot

robot = Robot()
heading = control.Heading(robot)  # Keep the robot still while this is made.
side_pid = PID(SIDE_KP, SIDE_KI, SIDE_KD, SIDE_MAX_ANGLE)  # noqa: F405
front_pid = PID(FRONT_KP, 0, FRONT_KD, BASE_SPEED)  # noqa: F405
COUNTS_FILE = "counts.txt"


def ms_since(start):
    """Milliseconds since start (a ticks_ms() value)."""
    return ticks_diff(ticks_ms(), start)


def read_floor():
    """The floor colour now: "white", "black", "silver", "red" or "green"."""
    return floor_colour(robot.colour())


def on_black():
    return read_floor() == "black"


def floor_alert(start_colour):
    """True at black, or at a red or green the robot wasn't already on."""
    return control.floor_alert(robot, start_colour)


def grid_heading():
    """The maze direction the robot is nearest to (a multiple of 90)."""
    return control.grid_heading(heading)


def turn(degrees):
    """Gyro turn, clockwise positive. Multiples of 90 land square on the maze."""
    return control.turn(robot, heading, degrees)


def drive_straight(speed, target):
    """One step of driving toward heading target. Negative speed reverses."""
    control.drive_straight(robot, heading, speed, target)


def drive_for(speed, ms):
    """Drive straight for ms. Returns False if it stopped early at floor_alert()."""
    return control.drive_for(robot, heading, speed, ms)


def signal(ms, *lines):
    """Stop and flash the OLED and LED for ms, showing lines."""
    control.signal(robot, ms, *lines)


def delete_file(name):
    """Delete a file. Does nothing if it isn't there."""
    try:
        os.remove(name)
    except OSError:
        pass
