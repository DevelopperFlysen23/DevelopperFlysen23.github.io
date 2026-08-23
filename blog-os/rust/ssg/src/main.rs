//! A minimal static site generator using only the Rust standard library.
//!
//! This tool reads a list of posts, each described by a title and a Markdown
//! body, and writes one HTML file per post plus an index page. The Markdown
//! support is intentionally small: it covers headings, bold text, inline
//! code, links, fenced code blocks, and unordered lists.

use std::fs;
use std::path::Path;

/// A single blog post.
struct Post {
    title: String,
    date: String,
    body: String,
}

/// Escape the five characters that are significant in HTML text.
fn escape_html(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    for ch in text.chars() {
        match ch {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '"' => out.push_str("&quot;"),
            '\'' => out.push_str("&#39;"),
            _ => out.push(ch),
        }
    }
    out
}

/// Apply inline transforms (bold, inline code, links) to a single line.
fn render_inline(line: &str) -> String {
    let escaped = escape_html(line);

    // Inline code: `code`
    let mut result = String::new();
    let mut rest = escaped.as_str();
    while let Some(start) = rest.find('`') {
        let (before, after) = rest.split_at(start);
        result.push_str(before);
        let after = &after[1..];
        if let Some(end) = after.find('`') {
            let (code, tail) = after.split_at(end);
            result.push_str("<code>");
            result.push_str(code);
            result.push_str("</code>");
            rest = &tail[1..];
        } else {
            result.push('`');
            rest = after;
        }
    }
    result.push_str(rest);

    // Bold: **text**
    let mut bolded = String::new();
    rest = result.as_str();
    while let Some(start) = rest.find("**") {
        let (before, after) = rest.split_at(start);
        bolded.push_str(before);
        let after = &after[2..];
        if let Some(end) = after.find("**") {
            let (inner, tail) = after.split_at(end);
            bolded.push_str("<strong>");
            bolded.push_str(inner);
            bolded.push_str("</strong>");
            rest = &tail[2..];
        } else {
            bolded.push_str("**");
            rest = after;
        }
    }
    bolded.push_str(rest);

    // Links: [label](url)
    let mut linked = String::new();
    rest = bolded.as_str();
    while let Some(start) = rest.find('[') {
        let (before, after) = rest.split_at(start);
        linked.push_str(before);
        let after = &after[1..];
        if let (Some(label_end), Some(url_start)) =
            (after.find(']'), after.find("]("))
        {
            let label = &after[..label_end];
            let url_part = &after[label_end + 2..];
            if let Some(url_end) = url_part.find(')') {
                let url = &url_part[..url_end];
                linked.push_str("<a href=\"");
                linked.push_str(url);
                linked.push_str("\">");
                linked.push_str(label);
                linked.push_str("</a>");
                rest = &url_part[url_end + 1..];
                continue;
            }
        }
        linked.push('[');
        rest = after;
    }
    linked.push_str(rest);
    linked
}

/// Convert a Markdown body into an HTML fragment.
fn markdown_to_html(markdown: &str) -> String {
    let lines: Vec<&str> = markdown.split('\n').collect();
    let mut out = String::new();
    let mut i = 0;
    let n = lines.len();

    while i < n {
        let line = lines[i];

        if line.trim_start().starts_with("```") {
            i += 1;
            let mut code = String::new();
            while i < n && !lines[i].trim_start().starts_with("```") {
                code.push_str(lines[i]);
                code.push('\n');
                i += 1;
            }
            i += 1;
            out.push_str("<pre><code>");
            out.push_str(&escape_html(&code));
            out.push_str("</code></pre>\n");
            continue;
        }

        if line.starts_with('#') {
            let level = line.chars().take_while(|c| *c == '#').count();
            let content = render_inline(line[level..].trim());
            out.push_str(&format!(
                "<h{0}>{1}</h{0}>\n",
                level.min(6),
                content
            ));
            i += 1;
            continue;
        }

        if line.trim_start().starts_with("- ") {
            out.push_str("<ul>\n");
            while i < n && lines[i].trim_start().starts_with("- ") {
                let item = render_inline(lines[i].trim_start()[2..].trim());
                out.push_str(&format!("<li>{}</li>\n", item));
                i += 1;
            }
            out.push_str("</ul>\n");
            continue;
        }

        if line.trim().is_empty() {
            i += 1;
            continue;
        }

        let mut paragraph = String::new();
        while i < n
            && !lines[i].trim().is_empty()
            && !lines[i].starts_with('#')
            && !lines[i].trim_start().starts_with("- ")
            && !lines[i].trim_start().starts_with("```")
        {
            if !paragraph.is_empty() {
                paragraph.push(' ');
            }
            paragraph.push_str(lines[i].trim());
            i += 1;
        }
        out.push_str("<p>");
        out.push_str(&render_inline(&paragraph));
        out.push_str("</p>\n");
    }

    out
}

/// Wrap an HTML fragment in the page template.
fn render_page(title: &str, date: &str, body: &str) -> String {
    format!(
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n\
         <title>{title} - blog-os</title>\n</head>\n<body>\n\
         <article>\n<h1>{title}</h1>\n\
         <p class=\"meta\">Published {date}</p>\n{body}</article>\n</body>\n</html>\n",
        title = title,
        date = date,
        body = body
    )
}

/// Write the index page listing every post.
fn render_index(posts: &[Post]) -> String {
    let mut items = String::new();
    for post in posts {
        let slug = slugify(&post.title);
        items.push_str(&format!(
            "<li><a href=\"{slug}.html\">{title}</a> ({date})</li>\n",
            slug = slug,
            title = post.title,
            date = post.date
        ));
    }
    format!(
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n\
         <title>blog-os</title>\n</head>\n<body>\n\
         <h1>Engineering notes</h1>\n<ul>\n{items}</ul>\n</body>\n</html>\n",
        items = items
    )
}

/// Build a filesystem-safe slug from a title.
fn slugify(title: &str) -> String {
    title
        .to_lowercase()
        .chars()
        .map(|c| if c.is_alphanumeric() { c } else { '-' })
        .collect::<String>()
        .trim_matches('-')
        .to_string()
}

/// Sample posts used when no source directory is provided.
fn sample_posts() -> Vec<Post> {
    vec![
        Post {
            title: String::from("Designing a Bounded Real-Time Scheduler"),
            date: String::from("2024-03-12"),
            body: String::from(
                "# Designing a Bounded Real-Time Scheduler\n\n\
                 A preemptive fixed-priority scheduler keeps the highest-priority \
                 ready task running.\n\n\
                 - Record expected tick.\n- Capture actual release.\n- Report delta.\n",
            ),
        },
        Post {
            title: String::from("Field-Upgradable Firmware with Signed Images"),
            date: String::from("2024-05-28"),
            body: String::from(
                "# Field-Upgradable Firmware\n\n\
                 The bootloader verifies a **signature** before accepting an image.\n\n\
                 ```c\nstruct image_header { uint32_t magic; };\n```\n",
            ),
        },
    ]
}

fn main() {
    let posts = sample_posts();
    let output_dir = Path::new("output");
    if let Err(e) = fs::create_dir_all(output_dir) {
        eprintln!("error: cannot create output directory: {}", e);
        std::process::exit(1);
    }

    for post in &posts {
        let slug = slugify(&post.title);
        let html = render_page(&post.title, &post.date, &markdown_to_html(&post.body));
        let path = output_dir.join(format!("{}.html", slug));
        if let Err(e) = fs::write(&path, html) {
            eprintln!("error: cannot write {}: {}", path.display(), e);
            std::process::exit(1);
        }
        println!("Wrote {}", path.display());
    }

    let index = render_index(&posts);
    let index_path = output_dir.join("index.html");
    if let Err(e) = fs::write(&index_path, index) {
        eprintln!("error: cannot write {}: {}", index_path.display(), e);
        std::process::exit(1);
    }
    println!("Wrote {}", index_path.display());
}
