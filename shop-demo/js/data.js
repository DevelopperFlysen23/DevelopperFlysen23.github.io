/* shop-demo — sample catalog + generative product images */
function prodImg(emoji, c1, c2, label) {
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' width='300' height='220' viewBox='0 0 300 220'>
    <defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='${c1}'/><stop offset='1' stop-color='${c2}'/></linearGradient></defs>
    <rect width='300' height='220' fill='#0e0c16'/>
    <rect x='40' y='30' width='220' height='160' rx='18' fill='url(#g)'/>
    <circle cx='240' cy='50' r='60' fill='#ffffff' opacity='0.10'/>
    <text x='150' y='118' font-size='68' text-anchor='middle' dominant-baseline='middle'>${emoji}</text>
    <rect x='0' y='196' width='300' height='24' fill='#000' opacity='0.35'/>
    <text x='14' y='213' font-size='13' font-weight='800' fill='#fff'>${label}</text>
  </svg>`;
  return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
}

const PRODUCTS = [
  { id: 1, name: "Aero Wireless Earbuds", c1: "#22d3ee", c2: "#3b82f6", cat: "Audio", price: 79, old: 99, rating: 4.6, badge: "SALE", desc: "Compact ANC earbuds with 28h total battery and a pocket-sized case." },
  { id: 2, name: "Pulse Smartwatch", c1: "#ff2e88", c2: "#fb7185", cat: "Wearables", price: 149, old: 0, rating: 4.8, badge: "NEW", desc: "AMOLED smartwatch with SpO2, GPS and 14-day battery life." },
  { id: 3, name: "Nova Mechanical Keyboard", c1: "#8b5cf6", c2: "#6366f1", cat: "Accessories", price: 119, old: 0, rating: 4.7, badge: "", desc: "Hot-swappable 75% board with tactile switches and RGB." },
  { id: 4, name: "Orbit Bluetooth Speaker", c1: "#22e08a", c2: "#10b981", cat: "Audio", price: 59, old: 69, rating: 4.3, badge: "SALE", desc: "360° sound, IPX7 waterproof, 20h playtime." },
  { id: 5, name: "Glide Ergo Mouse", c1: "#ff8a00", c2: "#ffb703", cat: "Accessories", price: 39, old: 0, rating: 4.4, badge: "", desc: "Vertical ergonomic mouse that reduces wrist strain." },
  { id: 6, name: "Helix Gaming Console", c1: "#ef4444", c2: "#f59e0b", cat: "Gaming", price: 399, old: 449, rating: 4.9, badge: "SALE", desc: "4K/120fps mini console with 1TB SSD and two controllers." },
  { id: 7, name: "Lumen Smart Bulb 4-pack", c1: "#14b8a6", c2: "#0ea5e9", cat: "Home", price: 29, old: 0, rating: 4.2, badge: "", desc: "16M colors, voice-assistant ready, schedule automation." },
  { id: 8, name: "Terra Robot Vacuum", c1: "#0ea5e9", c2: "#6366f1", cat: "Home", price: 229, old: 279, rating: 4.5, badge: "SALE", desc: "LiDAR mapping, self-emptying dock, app control." },
  { id: 9, name: "Vortex VR Headset", c1: "#a855f7", c2: "#7c3aed", cat: "Gaming", price: 349, old: 0, rating: 4.6, badge: "NEW", desc: "Studio-grade VR with pancake lenses and inside-out tracking." },
  { id: 10, name: "Chip Dev Board Pro", c1: "#22c55e", c2: "#eab308", cat: "Electronics", price: 45, old: 0, rating: 4.7, badge: "", desc: "Dual-core MCU board with Wi-Fi/BLE and 40 pins." },
  { id: 11, name: "Echo USB Microphone", c1: "#f43f5e", c2: "#fb7185", cat: "Audio", price: 89, old: 109, rating: 4.4, badge: "SALE", desc: "Cardioid condenser mic with zero-latency monitoring." },
  { id: 12, name: "Nimbus Power Bank", c1: "#3b82f6", c2: "#22d3ee", cat: "Electronics", price: 35, old: 0, rating: 4.5, badge: "", desc: "20,000mAh, 65W PD fast charge, charges a laptop." },
];
PRODUCTS.forEach((p) => (p.img = prodImg(p.emoji, p.c1, p.c2, p.name)));
const SHOP_CATS = [...new Set(PRODUCTS.map((p) => p.cat))].sort();
