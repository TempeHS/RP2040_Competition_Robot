"""Robot hardware. Speeds are -100..100, distances mm, gyro deg/s clockwise."""

from machine import I2C, Pin, PWM

import hardware
from servo import Servo
from vl53l0x import VL53L0X
from ssd1306 import SSD1306
from veml6040 import VEML6040
from lsm6ds3 import LSM6DS3


def _pulse(stop_us, speed, reversed_):
    speed = max(-100, min(100, speed))
    if reversed_:
        speed = -speed
    if speed == 0:
        return stop_us
    offset = (
        hardware.SERVO_DEADBAND_US
        + abs(speed) * (hardware.SERVO_RANGE_US - hardware.SERVO_DEADBAND_US) / 100
    )
    return stop_us + offset if speed > 0 else stop_us - offset


class Robot:
    """Servos start now; each sensor starts on first use, so a test only needs its own parts."""

    def __init__(self):
        self.left = Servo(
            PWM(Pin(hardware.LEFT_SERVO_PIN)), dead_zone_us=hardware.LEFT_STOP_US
        )
        self.right = Servo(
            PWM(Pin(hardware.RIGHT_SERVO_PIN)), dead_zone_us=hardware.RIGHT_STOP_US
        )
        self.stop()
        self.buses = [
            I2C(
                0,
                sda=Pin(hardware.I2C0_PINS[0]),
                scl=Pin(hardware.I2C0_PINS[1]),
                freq=hardware.I2C_FREQ,
            ),
            I2C(
                1,
                sda=Pin(hardware.I2C1_PINS[0]),
                scl=Pin(hardware.I2C1_PINS[1]),
                freq=hardware.I2C_FREQ,
            ),
        ]
        self._devices = {}
        self._led = Pin(hardware.LED_PIN, Pin.OUT, value=0)

    def _device(self, name, cls, bus):
        if name not in self._devices:
            self._devices[name] = cls(self.buses[bus])
        return self._devices[name]

    def drive(self, left, right):
        self.left.set_duty(_pulse(hardware.LEFT_STOP_US, left, hardware.LEFT_REVERSED))
        self.right.set_duty(
            _pulse(hardware.RIGHT_STOP_US, right, hardware.RIGHT_REVERSED)
        )

    def stop(self):
        self.left.stop()
        self.right.stop()

    def front_mm(self):
        return self._device("front", VL53L0X, hardware.FRONT_TOF_BUS).read()

    def side_mm(self):
        return self._device("side", VL53L0X, hardware.SIDE_TOF_BUS).read()

    def gyro_dps(self):
        gyro = self._device("gyro", LSM6DS3, hardware.GYRO_BUS)
        return hardware.GYRO_SIGN * hardware.GYRO_SCALE * gyro.read()

    def colour(self):
        """Raw (red, green, blue, white) counts."""
        return self._device("colour", VEML6040, hardware.COLOUR_BUS).read()

    def show(self, *lines, invert=False):
        """Up to 6 lines of 8 characters (4 or fewer get wider spacing)."""
        oled = self._device("oled", SSD1306, hardware.OLED_BUS)
        pitch = 12 if len(lines) <= 4 else 8
        oled.fill(1 if invert else 0)
        for row, line in enumerate(lines[:6]):
            oled.text(str(line)[:8], 0, row * pitch, 0 if invert else 1)
        oled.show()

    def light(self, on):
        """The Pico's on-board LED."""
        self._led.value(1 if on else 0)
