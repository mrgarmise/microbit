"""AIDA D01 dimensions in mm. Front is +Y, up +Z, audience right −X."""
from math import cos, pi, radians

REVISION = "D01"
JAR_ID = 294
JAR_OD = 300
JAR_CLEAR_HEIGHT = 207
COVER_BASE_Z = 6
LID_RIM_Z = COVER_BASE_Z + JAR_CLEAR_HEIGHT
LID_THICKNESS = 3
JAR_OD_SHIFT = JAR_OD / 2 - 150
EYE_X = 23
EYE_Y = 69
EYE_Z = 157
GLOBE = 16
YAW = 35
PITCH = 22
MASK_BACK = 97
MASK_OFFSET_Y = 8
MATRIX_Y = 94
MATRIX_Z = 128.5
TRAVEL = 16
FOLLOWER_R = 60
FOLLOWER_OD = 10
GROOVE_WIDTH = 10.8
CAM_INNER = 21
CAM_OUTER = 85
CAM_Z = 72
CAM_HEIGHT = 10
DWELL = 3
RAMP = 28
GEAR_MODULE = 1.25
RING_TEETH = 84
PINION_TEETH = 18
MOTOR_CENTER = (RING_TEETH + PINION_TEETH) * GEAR_MODULE / 2 + .22
ARM_Z = 61
RAIL_Z = 99
ROD_X = 16
SEAT_TIME_S = 3.6
STAGES = ('Factory Fresh', 'Overworked', 'Disillusioned', 'Warranty Expired')
GRAY = (0, 1, 3, 2)

def lift(deg):
    """Symmetric cycloidal rise with zero velocity and acceleration at joins."""
    from math import sin
    distance = abs((deg + 180) % 360 - 180)
    t = min(1, max(0, (distance - DWELL) / RAMP))
    return TRAVEL * (t - sin(2*pi*t)/(2*pi))

def polar(radius, deg):
    angle = radians(deg)
    return -radius * __import__('math').sin(angle), radius*cos(angle)
