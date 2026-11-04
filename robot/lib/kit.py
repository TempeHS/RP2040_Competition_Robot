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


class _Robot(Robot):
    """The robot, keeping the gyro heading up to date on every read and drive."""

    def side_mm(self):
        mm = Robot.side_mm(self)
        heading.update()
        # Driving straight along a wall: let the wall keep the gyro square.
        if _status["straight"] > 0:
            heading.align(mm, _status["straight"])
        return mm

    def front_mm(self):
        mm = Robot.front_mm(self)
        heading.update()
        return mm

    def colour(self):
        rgbw = Robot.colour(self)
        heading.update()
        return rgbw

    def drive(self, left, right):
        heading.update()
        Robot.drive(self, left, right)

    def stop(self):
        _status["straight"] = 0
        if heading:  # Robot() stops the wheels before the gyro is set up.
            heading.update()
        Robot.stop(self)


STATUS_MS = 300  # Redraw the status at most this often (a redraw takes ~35 ms).
# target: heading being steered toward. straight: forward speed while driving
# straight (0 while turning or stopped), used for wall alignment.
_status = {"state": None, "ms": 0, "target": 0.0, "straight": 0}
heading = None
robot = _Robot()
robot.show("GYRO", "KEEP", "STILL")
heading = control.Heading(robot)  # Measures the gyro at rest: keep still.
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
    """True when the floor changes from start_colour to black, red or green."""
    return control.floor_alert(robot, start_colour)


def grid_heading():
    """The maze direction the robot is nearest to (a multiple of 90)."""
    return control.grid_heading(heading)


def turn(degrees):
    """Gyro turn, clockwise positive. Multiples of 90 land square on the maze."""
    _status["straight"] = 0
    return control.turn(robot, heading, degrees)


def drive_straight(speed, target):
    """One step of driving toward heading target. Negative speed reverses."""
    _status["target"] = target
    _status["straight"] = speed
    control.drive_straight(robot, heading, speed, target)




def status(state, side, front, colour):
    """Show what the robot is doing and what it measures, on the OLED and the console.

    STATE    what the main loop is doing
    S 85     side distance (mm)
    F 812    front distance (mm)
    H 359    heading, 0-359 (clockwise +, 0 = start direction)
    T 0      heading the robot is steering toward, 0-359
    white    floor colour
    """
    if state == _status["state"] and ms_since(_status["ms"]) < STATUS_MS:
        return
    _status["state"], _status["ms"] = state, ticks_ms()
    lines = (
        state,
        "S " + str(side),
        "F " + str(front),
        "H " + str(round(heading.angle) % 360),
        "T " + str(round(_status["target"]) % 360),
        colour,
    )
    robot.show(*lines)
    print(" ".join(lines))


def drive_for(speed, ms):
    """Drive straight for ms. Returns False if it stopped early at floor_alert()."""
    _status["straight"] = speed
    done = control.drive_for(robot, heading, speed, ms)
    _status["straight"] = 0
    return done


def signal(ms, *lines):
    """Stop and flash the OLED and LED for ms, showing lines."""
    control.signal(robot, ms, *lines)


def delete_file(name):
    """Delete a file. Does nothing if it isn't there."""
    try:
        os.remove(name)
    except OSError:
        pass
