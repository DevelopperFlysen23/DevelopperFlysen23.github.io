/* dev-toolkit — tool metadata + generative SVG covers */
const TOOL_COVERS = {};
function coverSVG(emoji, c1, c2, label) {
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='320' height='200' viewBox='0 0 320 200'>
    <defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='${c1}'/><stop offset='1' stop-color='${c2}'/></linearGradient></defs>
    <rect width='320' height='200' fill='url(#g)'/>
    <circle cx='260' cy='40' r='70' fill='#ffffff' opacity='0.08'/>
    <circle cx='40' cy='180' r='50' fill='#ffffff' opacity='0.06'/>
    <text x='160' y='108' font-size='64' text-anchor='middle' dominant-baseline='middle'>${emoji}</text>
    <text x='160' y='170' font-size='16' font-weight='800' fill='#ffffff' text-anchor='middle' opacity='0.92'>${label}</text>
  </svg>`;
  return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
}

const TOOLS = [
  { id: "json", name: "JSON Formatter", c1: "#22d3ee", c2: "#3b82f6", desc: "Pretty-print, minify & validate JSON." },
  { id: "base64", name: "Base64", c1: "#8b5cf6", c2: "#6366f1", desc: "Encode / decode text to Base64." },
  { id: "url", name: "URL Codec", c1: "#22e08a", c2: "#10b981", desc: "Percent-encode / decode URLs & params." },
  { id: "hash", name: "Hash Generator", c1: "#ff8a00", c2: "#ffb703", desc: "SHA-1 / 256 / 384 / 512 digests." },
  { id: "color", name: "Color Converter", c1: "#ff2e88", c2: "#fb7185", desc: "Hex  to  RGB  to  HSL with live swatch." },
  { id: "time", name: "Timestamp", c1: "#14b8a6", c2: "#0ea5e9", desc: "Unix  to  human-readable date." },
  { id: "regex", name: "Regex Tester", c1: "#ef4444", c2: "#f59e0b", desc: "Live match highlighting & count." },
  { id: "uuid", name: "UUID Generator", c1: "#a855f7", c2: "#7c3aed", desc: "RFC-4122 v4 identifiers." },
  { id: "lorem", name: "Lorem Ipsum", c1: "#0ea5e9", c2: "#6366f1", desc: "Generate placeholder paragraphs." },
  { id: "case", name: "Case Converter", c1: "#f43f5e", c2: "#fb7185", desc: "camelCase, snake_case, kebab…" },
  { id: "md", name: "Markdown Preview", c1: "#10b981", c2: "#14b8a6", desc: "Live Markdown  to  HTML render." },
];

TOOLS.forEach((t) => (t.cover = coverSVG(t.icon, t.c1, t.c2, t.name)));
