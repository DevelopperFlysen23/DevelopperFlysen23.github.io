# Portfolio — Web Projects Collection

This repository is the personal portfolio of an **Industrial IT Engineer** (IoT · Embedded · Robotics · Software Engineering), plus a set of self-contained **demo web applications** built with vanilla HTML / CSS / JavaScript (no frameworks, no build step).

## What's inside

| Path | Project | Type |
|------|---------|------|
| `portfolio.html` | Main terminal-style portfolio (16 projects) | Static |
| `anime-stream/` | ANIME//STREAM — anime streaming platform | SPA |
| `dev-toolkit/` | DEV//TOOLKIT — 11 developer utilities | SPA |
| `resume-builder/` | RESUME//BUILDER — CV builder & exporter | SPA |
| `blog-os/` | BLOG//OS — static engineering blog | SPA |
| `shop-demo/` | SHOP//DEMO — storefront demo | SPA |
| `robotics-lab/` | ROBOTICS//LAB — IK arm simulation | Canvas |
| `scada-view/` | SCADA//VIEW — industrial HMI simulation | Canvas/SVG |

All apps are client-side only. No data leaves the browser; illustrations are generated as inline SVG. Shared UI lives in `common.css` (each sub-site links it via `../common.css`).

## Deploy to GitHub Pages

Everything is plain static files, so deploy the **whole repository**:

1. Create a GitHub repo and push this folder.
2. **Settings → Pages** → Source: *Deploy from a branch* → Branch: `main` (or `master`), folder `/ (root)`.
3. After ~1 min your sites are live at:
   - Portfolio: `https://<user>.github.io/<repo>/`
   - Anime: `https://<user>.github.io/<repo>/anime-stream/`
   - Dev Toolkit: `https://<user>.github.io/<repo>/dev-toolkit/`
   - Resume Builder: `https://<user>.github.io/<repo>/resume-builder/`
   - Blog OS: `https://<user>.github.io/<repo>/blog-os/`
   - Shop Demo: `https://<user>.github.io/<repo>/shop-demo/`
   - Robotics Lab: `https://<user>.github.io/<repo>/robotics-lab/`
   - SCADA View: `https://<user>.github.io/<repo>/scada-view/`

The `.nojekyll` file disables Jekyll so paths and assets are served verbatim.

> To preview locally: open any `index.html` directly, or run `python -m http.server` in a site folder.
