import time


class PIDController:
    """Discrete PID controller with clamping anti-windup."""

    def __init__(self, kp, ki, kd, dt, output_min=None, output_max=None):
        self.kp = float(kp)
        self.ki = float(ki)
        self.kd = float(kd)
        self.dt = float(dt)
        self.out_min = output_min
        self.out_max = output_max
        self.integral = 0.0
        self.prev_error = 0.0
        self.last_output = 0.0

    def reset(self):
        self.integral = 0.0
        self.prev_error = 0.0
        self.last_output = 0.0

    def update(self, setpoint, measurement):
        """Compute the control output for the current cycle."""
        error = setpoint - measurement
        self.integral += error * self.dt

        derivative = (error - self.prev_error) / self.dt
        output = self.kp * error + self.ki * self.integral + self.kd * derivative

        if self.out_min is not None and self.out_max is not None:
            if output > self.out_max:
                output = self.out_max
                self.integral -= error * self.dt
            elif output < self.out_min:
                output = self.out_min
                self.integral -= error * self.dt

        self.prev_error = error
        self.last_output = output
        return output


if __name__ == "__main__":
    pid = PIDController(kp=2.0, ki=0.5, kd=0.1, dt=0.01,
                        output_min=-12.0, output_max=12.0)
    pos = 0.0
    for _ in range(200):
        u = pid.update(1.0, pos)
        pos += u * 0.01
    print("final position:", pos, "output:", pid.last_output)
