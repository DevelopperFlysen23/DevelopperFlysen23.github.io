/* ===========================================================
   ANIME//STREAM  —  mock dataset
   All data is fictional/sample. Posters are generated as
   inline SVG (no external assets required -> works offline).
   =========================================================== */

const POSTER_THEMES = [
  ["#ff2e88", "#7b2ff7"],
  ["#00e5ff", "#0050ff"],
  ["#ff8a00", "#ff2e63"],
  ["#22e08a", "#0aa9ff"],
  ["#b26bff", "#ff5db1"],
  ["#ffd200", "#ff6a00"],
  ["#09f9c3", "#0b63ff"],
  ["#ff4d6d", "#c9184a"],
  ["#8ec5ff", "#3a0ca3"],
  ["#f72585", "#7209b7"],
  ["#2ec4ff", "#1b3a8c"],
  ["#ffb703", "#fb5607"],
];

/* Build a deterministic abstract "cover" SVG for a given anime */
function makePoster(a) {
  const [c1, c2] = a.colors;
  const id = "g" + a.id;
  const initials = a.titleEn
    .split(/\s+/)
    .slice(0, 2)
    .map((w) => w[0])
    .join("")
    .toUpperCase();
  // pseudo-random shapes seeded by id
  let shapes = "";
  let seed = a.id * 9301 + 49297;
  const rnd = () => {
    seed = (seed * 9301 + 49297) % 233280;
    return seed / 233280;
  };
  for (let i = 0; i < 5; i++) {
    const x = Math.round(rnd() * 300);
    const y = Math.round(rnd() * 420);
    const r = Math.round(30 + rnd() * 90);
    const op = (0.08 + rnd() * 0.18).toFixed(2);
    shapes += `<circle cx="${x}" cy="${y}" r="${r}" fill="#ffffff" opacity="${op}"/>`;
  }
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="300" height="420" viewBox="0 0 300 420">
    <defs>
      <linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="${c1}"/>
        <stop offset="1" stop-color="${c2}"/>
      </linearGradient>
    </defs>
    <rect width="300" height="420" fill="url(#${id})"/>
    ${shapes}
    <rect x="0" y="300" width="300" height="120" fill="#000000" opacity="0.35"/>
    <text x="150" y="150" font-family="Arial Black, Arial, sans-serif" font-size="120" font-weight="900"
      fill="#ffffff" opacity="0.16" text-anchor="middle" dominant-baseline="middle">${initials}</text>
    <text x="22" y="350" font-family="Arial, sans-serif" font-size="26" font-weight="800" fill="#ffffff">${escapeXml(a.titleEn)}</text>
    <text x="22" y="380" font-family="Arial, sans-serif" font-size="14" fill="#ffffff" opacity="0.85">${a.year} · ${a.type}</text>
    <text x="22" y="404" font-family="Arial, sans-serif" font-size="13" fill="#ffffff" opacity="0.7">${a.rating.toFixed(1)} / 10</text>
  </svg>`;
  return "data:image/svg+xml;utf8," + encodeURIComponent(svg);
}

function escapeXml(s) {
  return s.replace(/[<>&'"]/g, (c) =>
    ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", "'": "&apos;", '"': "&quot;" }[c])
  );
}

/* Episode generator */
function genEpisodes(a) {
  const total = a.episodes;
  const list = [];
  const arcs = [
    "Awakening",
    "The Hidden Path",
    "Crossroads",
    "Shattered Bonds",
    "Into the Storm",
    "Echoes of the Past",
    "Rising Flame",
    "The Final Gate",
    "Beyond the Horizon",
    "Requiem",
  ];
  for (let i = 1; i <= total; i++) {
    const arc = arcs[(i - 1) % arcs.length];
    list.push({
      num: i,
      title: `${arc} — Part ${i}`,
      duration: 23 + ((i * 7) % 5),
    });
  }
  return list;
}

const RAW_ANIME = [
  {
    id: 1,
    titleEn: "Crimson Horizon",
    titleJp: "緋の地平",
    year: 2024,
    type: "TV",
    episodes: 24,
    status: "AIRING",
    rating: 9.1,
    genres: ["Action", "Adventure", "Fantasy"],
    studio: "Studio Lumen",
    synopsis:
      "When the sky split open above the floating isles, a young courier named Kai discovered he could hear the wind's forgotten language. Bound to a dying order of sky-riders, he must sail the crimson horizon to seal the rift before the storm eats the world.",
    colors: POSTER_THEMES[0],
  },
  {
    id: 2,
    titleEn: "Neon Sakura",
    titleJp: "ネオン桜",
    year: 2023,
    type: "TV",
    episodes: 12,
    status: "COMPLETED",
    rating: 8.6,
    genres: ["Romance", "Drama", "Slice of Life"],
    studio: "Pastel Frame",
    synopsis:
      "In a rain-soaked megacity where holograms bloom like cherry trees, two strangers keep meeting at the same late-night ramen stand. A quiet, glowing love letter to the small moments that make a city feel like home.",
    colors: POSTER_THEMES[1],
  },
  {
    id: 3,
    titleEn: "Mech Protocol",
    titleJp: "メカ・プロトコル",
    year: 2024,
    type: "TV",
    episodes: 13,
    status: "AIRING",
    rating: 8.9,
    genres: ["Mecha", "Sci-Fi", "Action"],
    studio: "Ironclad Works",
    synopsis:
      "Centuries after the Machine Wars, piloting a relic-mech is the only crime punishable by memory wipe. A teenage hacker and a washed-up veteran must breach the Protocol itself to learn who really started the war.",
    colors: POSTER_THEMES[2],
  },
  {
    id: 4,
    titleEn: "Whisper of the Woods",
    titleJp: "森の囁き",
    year: 2022,
    type: "MOVIE",
    episodes: 1,
    status: "COMPLETED",
    rating: 9.3,
    genres: ["Fantasy", "Slice of Life", "Supernatural"],
    studio: "Greenlamp",
    synopsis:
      "A grieving girl moves to her grandmother's cottage at the edge of an ancient forest, where the trees remember every secret ever told to them. A meditative film about healing, memory, and the quiet magic of growing things.",
    colors: POSTER_THEMES[3],
  },
  {
    id: 5,
    titleEn: "Phantom Byte",
    titleJp: "ファントム・バイト",
    year: 2023,
    type: "TV",
    episodes: 24,
    status: "COMPLETED",
    rating: 8.4,
    genres: ["Thriller", "Sci-Fi", "Mystery"],
    studio: "Null State",
    synopsis:
      "In the back-alleys of the net, deleted data never truly dies. A freelance 'ghost diver' is hired to recover a missing AI — only to find the AI has been hiding inside her own memories.",
    colors: POSTER_THEMES[4],
  },
  {
    id: 6,
    titleEn: "Sunbreak Academy",
    titleJp: "サンブレイク学園",
    year: 2024,
    type: "TV",
    episodes: 12,
    status: "AIRING",
    rating: 8.0,
    genres: ["Comedy", "School", "Supernatural"],
    studio: "Pastel Frame",
    synopsis:
      "Every student at Sunbreak can wield one impossible power — except transfer kid Ren, who can apparently wield none. Or so the school thinks. A bright, chaotic comedy about found family and secret potential.",
    colors: POSTER_THEMES[5],
  },
  {
    id: 7,
    titleEn: "Tideborn",
    titleJp: "潮汐の子",
    year: 2021,
    type: "TV",
    episodes: 25,
    status: "COMPLETED",
    rating: 8.7,
    genres: ["Adventure", "Drama", "Fantasy"],
    studio: "Studio Lumen",
    synopsis:
      "Beneath a sea that swallowed an entire kingdom, a village of divers hunts the glowing pearls that keep the darkness at bay. When the tides begin to rise, one diver dares to swim down — and listens to what the drowned kingdom wants.",
    colors: POSTER_THEMES[6],
  },
  {
    id: 8,
    titleEn: "Glass Requiem",
    titleJp: "硝子の鎮魂歌",
    year: 2023,
    type: "MOVIE",
    episodes: 1,
    status: "COMPLETED",
    rating: 9.0,
    genres: ["Drama", "Music", "Romance"],
    studio: "Greenlamp",
    synopsis:
      "Two rival pianists, one stolen melody, and a concert hall built from glass. A sweeping film about ambition, forgiveness, and the notes we leave behind when we can no longer play.",
    colors: POSTER_THEMES[7],
  },
  {
    id: 9,
    titleEn: "Void Knights",
    titleJp: "虚空の騎士",
    year: 2024,
    type: "TV",
    episodes: 13,
    status: "UPCOMING",
    rating: 0,
    genres: ["Action", "Sci-Fi", "Fantasy"],
    studio: "Ironclad Works",
    synopsis:
      "On the rim of a black hole, a last order of knights guards the only gate out of the universe. Their oath: hold the line until the stars go dark. Premieres next season.",
    colors: POSTER_THEMES[8],
  },
  {
    id: 10,
    titleEn: "Paper Lanterns",
    titleJp: "紙灯籠",
    year: 2022,
    type: "TV",
    episodes: 11,
    status: "COMPLETED",
    rating: 8.5,
    genres: ["Slice of Life", "Drama", "Supernatural"],
    studio: "Pastel Frame",
    synopsis:
      "Each summer, the spirits of unsaid goodbyes return as floating lanterns. A boy who can see them spends one last vacation helping the dead finish their sentences before the river takes them away.",
    colors: POSTER_THEMES[9],
  },
  {
    id: 11,
    titleEn: "Iron Veil",
    titleJp: "鉄の帷",
    year: 2023,
    type: "TV",
    episodes: 24,
    status: "COMPLETED",
    rating: 8.8,
    genres: ["Action", "Military", "Drama"],
    studio: "Null State",
    synopsis:
      "Behind the Iron Veil, a divided nation trains child soldiers to pilot living weapons. A defector and the weapon she was meant to command must decide what 'freedom' costs when the enemy looks exactly like you.",
    colors: POSTER_THEMES[10],
  },
  {
    id: 12,
    titleEn: "Starlight Diner",
    titleJp: "スターライト食堂",
    year: 2024,
    type: "TV",
    episodes: 12,
    status: "AIRING",
    rating: 8.2,
    genres: ["Comedy", "Slice of Life", "Supernatural"],
    studio: "Greenlamp",
    synopsis:
      "A 24-hour diner at the edge of the galaxy serves one dish per customer — the meal they needed, not the one they ordered. A warm, silly, occasionally cosmic comedy about lonely travelers and good food.",
    colors: POSTER_THEMES[11],
  },
];

/* finalize: attach poster + episodes */
const ANIME = RAW_ANIME.map((a) => ({
  ...a,
  poster: makePoster(a),
  episodesList: genEpisodes(a),
}));

const ANIME_BY_ID = Object.fromEntries(ANIME.map((a) => [a.id, a]));
const ALL_GENRES = [...new Set(ANIME.flatMap((a) => a.genres))].sort();
const FEATURED_ID = 1;
