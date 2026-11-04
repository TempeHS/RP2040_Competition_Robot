"""Platform hardware settings. Built into the firmware: students don't edit this.

Measured on the competition robot.
"""

# Servos (continuous rotation). Speed x 2.5 = mm/s; 10 or less stalls.
LEFT_SERVO_PIN = 14
RIGHT_SERVO_PIN = 15
LEFT_STOP_US = 1500
RIGHT_STOP_US = 1500
LEFT_REVERSED = False
RIGHT_REVERSED = True
SERVO_DEADBAND_US = 30
SERVO_RANGE_US = 500
MIN_SPEED = 20  # Lowest speed that moves (50 mm/s) or spins (35 deg/s).
MM_PER_S_PER_SPEED = 2.5  # Measured: speed 40 = 100 mm/s.
LED_PIN = "LED"  # On-board LED (Pico and Pico W).

# I2C. GP4/GP5 can only be I2C0; GP2/GP3 can only be I2C1.
I2C0_PINS = (4, 5)
I2C1_PINS = (2, 3)
I2C_FREQ = 100_000
FRONT_TOF_BUS = 1
OLED_BUS = 1
SIDE_TOF_BUS = 0
COLOUR_BUS = 0
GYRO_BUS = 0

# Gyro: clockwise reads positive, 90 deg reads 90 deg.
GYRO_SIGN = -1
GYRO_SCALE = 1.0

# Wall alignment: while driving straight along a wall, kit squares the gyro to it.
ALIGN_MS = 1000  # Wall length (in time) used for each correction.
ALIGN_GAIN = 0.3  # Fraction of the gyro error corrected each time.
