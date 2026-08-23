// Minimal 2-link planar arm simulation.
// Forward kinematics and a fixed-step simulation loop that prints joint
// angles each tick. No external dependencies.

const L1: f64 = 1.0;
const L2: f64 = 1.0;
const DT: f64 = 0.01;

struct Arm {
    theta1: f64,
    theta2: f64,
}

impl Arm {
    fn new(theta1: f64, theta2: f64) -> Self {
        Arm { theta1, theta2 }
    }

    fn forward_kinematics(&self) -> (f64, f64) {
        let x = L1 * self.theta1.cos() + L2 * (self.theta1 + self.theta2).cos();
        let y = L1 * self.theta1.sin() + L2 * (self.theta1 + self.theta2).sin();
        (x, y)
    }

    fn step(&mut self, omega1: f64, omega2: f64) {
        self.theta1 += omega1 * DT;
        self.theta2 += omega2 * DT;
    }
}

fn main() {
    let mut arm = Arm::new(0.0, 0.0);
    let omega1 = 0.2;
    let omega2 = -0.1;

    for tick in 0..100 {
        arm.step(omega1, omega2);
        let (x, y) = arm.forward_kinematics();
        println!(
            "tick={} theta1={:.3} theta2={:.3} x={:.3} y={:.3}",
            tick, arm.theta1, arm.theta2, x, y
        );
    }
}
