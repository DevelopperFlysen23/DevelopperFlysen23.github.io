# dev-toolkit

Eleven client-side developer utilities shipped as a browser application
(`index.html`, `css/`, `js/`), complemented by backend tooling in Python,
Rust, and Go. All backend code is dependency-light and focuses on common
engineering tasks: formatting, conversion, and generation.

## Utilities

The web app exposes eleven utilities. The backend modules below mirror and
extend them for command-line and service use.

1. JSON formatter / minifier
2. YAML-ish serializer (see Python `to_yaml` / `from_yaml`)
3. Base64 encode / decode
4. Hash tool (SHA-256, SHA-1, MD5 via hashlib; FNV-1a in the Rust CLI)
5. Timestamp converter (Unix <-> ISO-8601)
6. UUID generator
7. URL encoder / decoder
8. Case converter
9. CSV to JSON
10. Diff viewer
11. Regex tester

## Python library

`python/tools.py` provides `to_yaml`, `from_yaml`, `b64_encode`,
`b64_decode`, `hash_string`, `hash_file`, `unix_to_iso`, `iso_to_unix`,
`generate_uuid`, and `now_unix`. Run it directly to see a demonstration:

```
python python/tools.py
```

## Rust CLI

A standard-library-only command-line interface in `rust/cli`:

```
cargo run -- base64 encode "hello world"
cargo run -- base64 decode "aGVsbG8gd29ybGQ="
cargo run -- hash "some text"
```

Subcommands: `base64 encode`, `base64 decode`, and `hash` (FNV-1a 64-bit).

## Go generator

`go/gen` scaffolds a project directory tree with seed files:

```
go run . my-project
```

It creates `src/`, `docs/`, `tests/`, a `Makefile`, `.gitignore`, and a
`README.md` using only the `os` package.

## License

MIT. See `LICENSE`.
