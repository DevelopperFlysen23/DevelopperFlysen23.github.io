/* resume-builder — default sample + template definitions */
const RS_TEMPLATES = [
  { id: "classic", name: "Classic", colors: ["#1f2937", "#374151"] },
  { id: "modern", name: "Modern", colors: ["#2563eb", "#7c3aed"] },
  { id: "compact", name: "Compact", colors: ["#0f766e", "#14b8a6"] },
];

function tplCover(name, c1, c2) {
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='220' height='280' viewBox='0 0 220 280'>
    <defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='${c1}'/><stop offset='1' stop-color='${c2}'/></linearGradient></defs>
    <rect width='220' height='280' fill='#fafafa'/><rect x='0' y='0' width='220' height='64' fill='url(#g)'/>
    <rect x='16' y='22' width='60' height='10' fill='#ffffff' opacity='0.9'/><rect x='16' y='40' width='120' height='7' fill='#ffffff' opacity='0.6'/>
    <rect x='16' y='86' width='90' height='9' fill='${c1}'/><rect x='16' y='104' width='188' height='5' fill='#d1d5db'/><rect x='16' y='114' width='170' height='5' fill='#d1d5db'/><rect x='16' y='124' width='180' height='5' fill='#d1d5db'/>
    <rect x='16' y='150' width='90' height='9' fill='${c2}'/><rect x='16' y='168' width='188' height='5' fill='#d1d5db'/><rect x='16' y='178' width='150' height='5' fill='#d1d5db'/><rect x='16' y='188' width='170' height='5' fill='#d1d5db'/>
    <rect x='16' y='214' width='90' height='9' fill='${c1}'/><rect x='16' y='232' width='188' height='5' fill='#d1d5db'/><rect x='16' y='242' width='140' height='5' fill='#d1d5db'/>
  </svg>`;
  return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
}
RS_TEMPLATES.forEach((t) => (t.cover = tplCover(t.name, t.colors[0], t.colors[1])));

const RS_SAMPLE = {
  template: "modern",
  name: "Alex Rivera",
  title: "Software Engineer",
  email: "alex.rivera@email.com",
  phone: "+1 (555) 012-3456",
  location: "Kigali, Rwanda",
  summary: "Full-stack engineer who loves turning messy problems into clean, shippable products. 4+ years building web platforms and developer tooling.",
  experience: [
    { company: "Nimbus Labs", role: "Backend Engineer", dates: "2022 — Present", bullets: ["Built a real-time API serving 2M req/day.", "Cut p95 latency by 38% with caching."] },
    { company: "Bright Apps", role: "Junior Developer", dates: "2020 — 2022", bullets: ["Shipped 12 features across 3 products.", "Wrote the team's first E2E test suite."] },
  ],
  education: [
    { school: "National University", degree: "B.Sc. Computer Science", dates: "2016 — 2020" },
  ],
  skills: ["JavaScript", "Python", "Node.js", "PostgreSQL", "Docker", "AWS"],
  projects: [
    { name: "DevToolkit", desc: "A browser-based suite of 11 developer utilities." },
    { name: "StreamHub", desc: "A demo anime streaming platform." },
  ],
};
