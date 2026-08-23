/* robotics-lab — info cards + generative icons */
function robIcon(c1, c2, label) {
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='300' height='200' viewBox='0 0 300 200'>
    <defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='${c1}'/><stop offset='1' stop-color='${c2}'/></linearGradient></defs>
    <rect width='300' height='200' fill='#0e0c16'/><rect x='30' y='30' width='240' height='140' rx='16' fill='url(#g)' opacity='0.9'/>
    <text x='150' y='114' font-size='54' font-weight='800' text-anchor='middle' dominant-baseline='middle' fill='#fff'>${label.split(' ').map(w=>w[0]).join('').slice(0,2).toUpperCase()}</text></svg>`;
  return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
}
const ROBOTS = [
  { id: "arm", name: "3-DOF Articulated Arm", c1: "#ff8a00", c2: "#ffb703", desc: "Servo-driven arm with inverse-kinematics end-effector control. Drag the target and watch it solve in real time.", specs: ["Links: 3", "DOF: 3", "Solver: CCD", "Control: drag / sliders"] },
  { id: "rover", name: "Differential Rover", c1: "#14b8a6", c2: "#0ea5e9", desc: "Two-wheel mobile base with encoder odometry and obstacle proximity sensing for maze navigation.", specs: ["Drive: differential", "Sensors: 3x ToF", "Comms: MQTT", "Use: indoor SLAM"] },
  { id: "copter", name: "Quadcopter", c1: "#8b5cf6", c2: "#6366f1", desc: "X-frame quadrotor with attitude stabilization and a gimbal camera for aerial inspection.", specs: ["Rotors: 4", "IMU: 6-DOF", "Modes: stabilize/alt-hold", "Payload: 800g"] },
];
ROBOTS.forEach((r) => (r.icon = robIcon(r.c1, r.c2, r.name)));
