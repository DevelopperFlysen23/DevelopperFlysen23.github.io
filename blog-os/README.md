# blog-os

A small static site generator for an engineering blog. Markdown posts in
`content/` are rendered to standalone HTML pages in `output/`, with an index
page that links every post. The generator is implemented twice: a Python
version (no third-party dependencies) and a Rust version using only the
standard library. Search is provided by a SQLite FTS5 index.

## Repository layout

```
blog-os/
  index.html            # existing frontend (not modified)
  css/                  # existing frontend styles
  js/                   # existing frontend scripts
  content/
    post1.md            # sample post: real-time scheduler
    post2.md            # sample post: signed firmware updates
  python/
    md_ext.py           # tiny Markdown-to-HTML converter, stdlib only
    generator.py        # static site generator (Python)
  rust/
    ssg/
      Cargo.toml        # crate "ssg", edition 2021
      src/main.rs       # minimal generator using only std
  sql/
    search.sql          # SQLite FTS5 search examples
  README.md
  LICENSE
```

## Python generator

`python/md_ext.py` implements a dependency-free Markdown-to-HTML converter
supporting ATX headings, bold text, inline code, links, fenced code blocks,
and unordered lists. `python/generator.py` reads every `*.md` file from
`content/`, extracts a leading metadata block (`---` delimited `key: value`),
renders the body with `md_ext`, and writes a complete page plus `index.html`
into `output/`.

```bash
cd blog-os
python python/generator.py content output
```

Posts may begin with a metadata block:

```markdown
---
title: Designing a Bounded Real-Time Scheduler
date: 2024-03-12
---

# Heading
Body text with **bold** and `code`.
```

## Rust alternative

`rust/ssg` is a crate that produces the same kind of output using only the
Rust standard library. It ships with two sample posts and writes them to
`output/`. It is intentionally small and `cargo check` clean.

```bash
cd rust/ssg
cargo run
```

The Rust converter mirrors the Python one: headings, bold, inline code, links,
fenced blocks, and lists are handled by pure string processing.

## Search with SQLite FTS5

`sql/search.sql` contains a schema and example queries for a SQLite FTS5
virtual table indexing post titles and bodies. It demonstrates `MATCH`
queries, `bm25()` ranking, prefix search, and `snippet()` for result
excerpts. Run it against a SQLite database that holds the indexed posts:

```bash
sqlite3 blog.db < sql/search.sql
```

## License

Released under the MIT License. See LICENSE.
