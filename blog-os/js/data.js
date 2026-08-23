/* blog-os — sample posts + generative covers */
const BLOG_COVERS = {};
function blogCover(emoji, c1, c2, label) {
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='400' height='220' viewBox='0 0 400 220'>
    <defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='${c1}'/><stop offset='1' stop-color='${c2}'/></linearGradient></defs>
    <rect width='400' height='220' fill='url(#g)'/>
    <circle cx='330' cy='40' r='90' fill='#ffffff' opacity='0.08'/>
    <text x='200' y='120' font-size='72' text-anchor='middle' dominant-baseline='middle'>${emoji}</text>
    <rect x='0' y='186' width='400' height='34' fill='#000' opacity='0.35'/>
    <text x='20' y='208' font-size='15' font-weight='800' fill='#fff'>${label}</text>
  </svg>`;
  return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
}

const POSTS = [
  { id: "rust-async", title: "Taming Async in Rust", c1: "#ff8a00", c2: "#ffb703", author: "Sam It", date: "2024-08-12", tags: ["Rust", "Concurrency"], excerpt: "A gentle tour of futures, runtimes and why your async code deadlocks.",
    content: "Async Rust is expressive but easy to misuse.\n\n## Why async?\nIt lets a single thread drive thousands of I/O tasks. The key idea is the **future** — a value that may not be ready yet.\n\n## Common pitfalls\n- Holding a lock across an `.await`\n- Forgetting to spawn CPU-heavy work on a blocking pool\n- Mixing runtimes (tokio vs async-std)\n\n> Rule of thumb: keep awaits short and never block the executor." },
  { id: "css-grid", title: "CSS Grid in 10 Minutes", c1: "#8b5cf6", c2: "#6366f1", author: "Lina Dev", date: "2024-07-30", tags: ["CSS", "Web"], excerpt: "The only layout system you actually need for modern UIs.",
    content: "Forget floats. Forget flexbox-only hacks.\n\n## The mental model\nA grid is just rows + columns. Place items with `grid-template` and let `auto-fit` do the magic.\n\n```css\n.grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(220px,1fr)); }\n```\n\nThat single rule gives you a responsive gallery with **zero media queries**." },
  { id: "mqtt-iot", title: "MQTT for Tiny Devices", c1: "#22e08a", c2: "#10b981", author: "Sam It", date: "2024-09-02", tags: ["IoT", "Networking"], excerpt: "How a 2KB protocol keeps thousands of sensors talking.",
    content: "MQTT is the lingua franca of IoT.\n\n## Pub/Sub\nDevices publish to *topics*; others subscribe. A broker routes messages. Simple, tiny, fire-and-forget.\n\n## Why it wins on hardware\n- Small header (2 bytes min)\n- Runs over TCP *and* websockets\n- QoS levels for reliability\n\nPair it with an ESP32 and you have a telemetry pipeline for the price of a coffee." },
  { id: "ai-edge", title: "Running AI on the Edge", c1: "#ff2e88", c2: "#fb7185", author: "Mara AI", date: "2024-09-20", tags: ["AI", "Embedded"], excerpt: "TinyML, quantization, and putting models where the data is.",
    content: "The cloud is not always the answer.\n\n## Edge advantages\n- No round-trips, low latency\n- Privacy — data stays on device\n- Works offline\n\n## The catch\nYou must **quantize**. An 8-bit model is ~4x smaller and runs fine on a Cortex-M. Tools like TensorFlow Lite Micro make this approachable." },
  { id: "git-habits", title: "Git Habits That Save You", c1: "#22d3ee", c2: "#3b82f6", author: "Lina Dev", date: "2024-06-18", tags: ["Git", "Workflow"], excerpt: "Small discipline, big payoff when things break at 2am.",
    content: "Commit often, rebase later.\n\n## Rules I follow\n1. One logical change per commit\n2. Write messages for *future you*\n3. Branch by intent (`feat/`, `fix/`)\n4. Never force-push shared branches\n\nA clean history is a debuggable history." },
  { id: "scada-basics", title: "SCADA, Demystified", c1: "#14b8a6", c2: "#0ea5e9", author: "Sam It", date: "2024-10-05", tags: ["Industrial", "IoT"], excerpt: "Sensors, RTUs, HMIs and the screens operators actually stare at.",
    content: "SCADA sounds scary; it's just monitoring + control.\n\n## The layers\n- Field devices (sensors, actuators)\n- RTU/PLC gathers them\n- SCADA server logs & alarms\n- HMI is what humans see\n\nThe HMI is where good UX matters most — a confused operator is a safety risk." },
];
POSTS.forEach((p) => (p.cover = blogCover(p.emoji, p.c1, p.c2, p.title)));
const ALL_TAGS = [...new Set(POSTS.flatMap((p) => p.tags))].sort();
