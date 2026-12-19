"""Forward kinematics for a jointed figure. Angles are absolute, in degrees, 0 = screen right, 90 = down."""
import math


def solve(root, bones):
    """bones: list of (joint_name, parent_name, length, angle). Returns {name: (x, y)}."""
    joints = dict(root)
    for name, parent, length, angle in bones:
        px, py = joints[parent]
        a = math.radians(angle)
        joints[name] = (px + length * math.cos(a), py + length * math.sin(a))
    return joints
