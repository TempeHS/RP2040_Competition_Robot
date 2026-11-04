"""Building blocks for the student code: PID, gyro heading and turns, straight
driving, floor colour and the victim signal.

drive_for() stops early at black, red or green (see floor_alert()).
"""

import math
from time import sleep_ms, ticks_ms, ticks_us, ticks_diff

import config
import hardware

# Turns "toward the wall" into clockwise-positive steering.
WALL_SIGN = -1 if config.WALL_SIDE == "left" else 1


class PID:
    def __init__(self, kp, ki, kd, limit):
        self.kp, self.ki, self.kd, self.limit = kp, ki, kd, limit
        self.reset()

    def reset(self):
        self.integral = 0.0
        self.last_error = None
        self.last_us = ticks_us()

    def update(self, error):
        now = ticks_us()
        dt = ticks_diff(now, self.last_us) / 1_000_000
        self.last_us = now
        derivative = 0.0
        if self.last_error is not None and dt > 0:
            derivative = (error - self.last_error) / dt
            self.integral += error * dt
            if self.ki:
                bound = self.limit / abs(self.ki)
                self.integral = max(-bound, min(bound, self.integral))
        self.last_error = error
        out = self.kp * error + self.ki * self.integral + self.kd * derivative
        return max(-self.limit, min(self.limit, out))


class Heading:
    """Gyro heading in degrees, clockwise positive, 0 = the way the robot faced at start.

    update() reads the gyro and adds the turn since the last call, so it must be
    called often. kit's robot calls it on every sensor read and drive command.
    Keep the robot still while this is created.
    """

    def __init__(self, robot):
        self.robot = robot
        robot.gyro_dps()  # Wake the gyro, then let it settle before measuring.
        sleep_ms(300)
        # The bias is the gyro's reading at rest. Measure it twice; if the two
        # don't agree the robot moved, so measure again.
        for _ in range(5):
            first, second = self._average(250), self._average(250)
            if abs(first - second) < 0.2:
                break
        self.bias = (first + second) / 2
        self.angle = 0.0
        self._wall = []  # (ms, side mm, angle off the grid) while following a wall
        self._last_rate = 0.0
        self._last_us = ticks_us()

    def _average(self, n):
        total = 0.0
        for _ in range(n):
            total += self.robot.gyro_dps()
            sleep_ms(2)
        return total / n

    def update(self):
        """Read the gyro, add the turn since the last call, return the heading."""
        try:
            rate = self.robot.gyro_dps() - self.bias
        except OSError:
            return self.angle
        now = ticks_us()
        dt = ticks_diff(now, self._last_us) / 1e6
        # Trapezoid (average of this and the last reading) for short gaps; after a
        # long gap the last reading is stale, so use this one alone.
        step = (rate + self._last_rate) / 2 if dt < 0.1 else rate
        self.angle += step * dt
        self._last_rate = rate
        self._last_us = now
        return self.angle

    def align(self, side_mm, speed):
        """Call on every wall-following step. Squares the gyro up to the wall.

        Over ALIGN_MS the change in side distance and the distance driven give the
        robot's real angle to the wall. The gyro is nudged toward it, so drift
        doesn't build up over a run. A gap or jump in the wall restarts it.
        """
        now = ticks_ms()
        off = self.angle - round(self.angle / 90) * 90
        w = self._wall
        following = abs(side_mm - config.SIDE_TARGET_MM) <= config.SIDE_BAND_MM
        if (
            not following
            or speed < hardware.MIN_SPEED
            or (w and (abs(side_mm - w[-1][1]) > 20 or ticks_diff(now, w[-1][0]) > 200))
        ):
            w.clear()
            if not following or speed < hardware.MIN_SPEED:
                return
        w.append((now, side_mm, off))
        ms = ticks_diff(now, w[0][0])
        if ms < hardware.ALIGN_MS:
            return
        travel = speed * hardware.MM_PER_S_PER_SPEED * ms / 1000
        ratio = max(-0.5, min(0.5, (side_mm - w[0][1]) / travel))
        real = -WALL_SIGN * math.degrees(math.asin(ratio))
        gyro = sum(p[2] for p in w) / len(w)
        fix = max(-2, min(2, hardware.ALIGN_GAIN * (gyro - real)))
        self.angle -= fix
        w.clear()

    def reset(self):
        self.angle = 0.0



def grid_heading(heading):
    """The maze direction the robot is closest to: a multiple of 90."""
    return round(heading.update() / 90) * 90


def at_least_min(speed, error):
    """Below MIN_SPEED the wheels don't move, so keep at least MIN_SPEED toward the target."""
    if abs(speed) >= hardware.MIN_SPEED:
        return speed
    return hardware.MIN_SPEED if error > 0 else -hardware.MIN_SPEED


def on_black(robot):
    return floor_colour(robot.colour()) == "black"


def floor_alert(robot, start):
    """True when the floor changes to black, red or green from `start` (the colour
    when the move began). A floor that already read that colour doesn't count, so a
    misread floor can't stop every move."""
    colour = floor_colour(robot.colour())
    return colour != start and colour in ("black", "red", "green")


def drive_straight(robot, heading, speed, target):
    """One step of driving straight (or reversing) while holding heading `target`."""
    steer = config.HEADING_KP * (target - heading.update())
    limit = abs(speed) / 2  # Keep both wheels turning the same way.
    steer = max(-limit, min(limit, steer))
    robot.drive(speed + steer, speed - steer)


def drive_for(robot, heading, speed, ms):
    """Drive straight for ms. Returns False if it stopped early for floor_alert()."""
    target = heading.update()
    colour = floor_colour(robot.colour())
    start = ticks_ms()
    while ticks_diff(ticks_ms(), start) < ms:
        if floor_alert(robot, colour):
            robot.stop()
            return False
        drive_straight(robot, heading, speed, target)
    robot.stop()
    return True


def signal(robot, ms, *lines):
    """Stop and flash the OLED and LED for ms: the victim indicator."""
    robot.stop()
    start = ticks_ms()
    on = True
    while ticks_diff(ticks_ms(), start) < ms:
        robot.light(on)
        robot.show(*lines, invert=on)
        on = not on
        sleep_ms(250)
    robot.light(False)
    robot.show(*lines)


def turn(robot, heading, degrees):
    """Spin by gyro, clockwise positive. Returns the error left in degrees.

    Multiples of 90 land on the maze grid (the start heading is 0), so small
    errors don't add up over a run. Turning on the spot can't enter a tile, so
    this doesn't stop for black.
    """
    pid = PID(config.TURN_KP, 0.0, config.TURN_KD, config.TURN_MAX_SPEED)
    target = heading.update() + degrees
    if degrees % 90 == 0:
        target = round(target / 90) * 90
    start = ticks_ms()
    while ticks_diff(ticks_ms(), start) < config.TURN_TIMEOUT_MS:
        error = target - heading.update()
        if abs(error) <= config.TURN_TOLERANCE_DEG:
            break
        speed = pid.update(error)
        robot.drive(at_least_min(speed, error), -at_least_min(speed, error))
        sleep_ms(5)
    robot.stop()
    settle(heading, 150)
    return target - heading.update()


def settle(heading, ms):
    """Wait ms after stopping, reading the gyro so the slow-down still counts."""
    start = ticks_ms()
    while ticks_diff(ticks_ms(), start) < ms:
        heading.update()
        sleep_ms(5)


def floor_colour(rgbw):
    """Classify (r, g, b, w): "black", "silver", "red", "green" or "white"."""
    r, g, b, w = rgbw
    if w <= config.BLACK_MAX_W:
        return "black"
    if w >= config.SILVER_MIN_W:
        return "silver"
    total = (r + g + b) or 1
    if r / total >= config.RED_RATIO:
        return "red"
    if g / total >= config.GREEN_RATIO:
        return "green"
    return "white"
