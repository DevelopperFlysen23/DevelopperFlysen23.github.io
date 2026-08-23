import numpy as np


L1 = 1.0
L2 = 1.0


def fk(theta1, theta2):
    """Forward kinematics for a 2-link planar arm.

    Returns the (x, y) position of the end-effector given joint angles
    in radians.
    """
    theta1 = float(theta1)
    theta2 = float(theta2)
    x = L1 * np.cos(theta1) + L2 * np.cos(theta1 + theta2)
    y = L1 * np.sin(theta1) + L2 * np.sin(theta1 + theta2)
    return np.array([x, y], dtype=float)


def ik(x, y):
    """Inverse kinematics for a 2-link planar arm.

    Returns the joint angles (theta1, theta2) in radians required to place
    the end-effector at (x, y) using the elbow-up solution. Raises
    ValueError when the target is outside the reachable workspace.
    """
    x = float(x)
    y = float(y)
    d2 = x * x + y * y
    d = np.sqrt(d2)
    reach = L1 + L2
    if d > reach or d < abs(L1 - L2):
        raise ValueError("Target outside reachable workspace")

    cos2 = (d2 - L1 * L1 - L2 * L2) / (2.0 * L1 * L2)
    cos2 = np.clip(cos2, -1.0, 1.0)
    theta2 = np.arccos(cos2)

    k1 = L1 + L2 * np.cos(theta2)
    k2 = L2 * np.sin(theta2)
    theta1 = np.arctan2(y, x) - np.arctan2(k2, k1)

    return theta1, theta2


if __name__ == "__main__":
    theta1, theta2 = ik(1.2, 0.4)
    pos = fk(theta1, theta2)
    print("joint angles:", theta1, theta2)
    print("end-effector:", pos)
