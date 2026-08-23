const DEVICES = [
  { id: "dht",   name: "DHT22",         ref: "U2", kind: "sensor",   pin: "GPIO4",  sigName: "DATA", x: 650, y: 120, type: "env" },
  { id: "pir",   name: "PIR",           ref: "U3", kind: "sensor",   pin: "GPIO5",  sigName: "OUT",  x: 650, y: 204, type: "motion" },
  { id: "pot",   name: "Potentiometer", ref: "R1", kind: "sensor",   pin: "GPIO34", sigName: "WIPER",x: 650, y: 288, type: "analog" },
  { id: "relay", name: "Relay",         ref: "K1", kind: "actuator", pin: "GPIO13", sigName: "IN",   x: 650, y: 372, type: "relay" },
  { id: "led",   name: "RGB LED",       ref: "D1", kind: "actuator", pin: "GPIO12", sigName: "CTRL", x: 650, y: 456, type: "led" },
  { id: "servo", name: "Servo",         ref: "M1", kind: "actuator", pin: "GPIO14", sigName: "PWM",  x: 650, y: 540, type: "servo" },
];

const LED_COLORS = [
  { name: "Red",    hex: "#e5484d" },
  { name: "Green",  hex: "#2ea66b" },
  { name: "Blue",   hex: "#4c8dff" },
  { name: "Amber",  hex: "#c98a1b" },
];
