//! devkit: a small command-line interface exposing developer utilities.
//!
//! Subcommands (standard library only):
//!   base64 encode <text>
//!   base64 decode <text>
//!   hash   <text>      (FNV-1a 64-bit, std-only, non-cryptographic)

use std::env;
use std::io::{self, Write};
use std::process;

/// Encodes bytes to Base64 using the standard alphabet.
fn base64_encode(input: &[u8]) -> String {
    const ALPHABET: &[u8; 64] =
        b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut out = String::new();
    let mut i = 0;
    while i < input.len() {
        let b0 = input[i] as u32;
        let b1 = if i + 1 < input.len() { input[i + 1] as u32 } else { 0 };
        let b2 = if i + 2 < input.len() { input[i + 2] as u32 } else { 0 };
        let n = (b0 << 16) | (b1 << 8) | b2;
        out.push(ALPHABET[((n >> 18) & 63) as usize] as char);
        out.push(ALPHABET[((n >> 12) & 63) as usize] as char);
        if i + 1 < input.len() {
            out.push(ALPHABET[((n >> 6) & 63) as usize] as char);
        } else {
            out.push('=');
        }
        if i + 2 < input.len() {
            out.push(ALPHABET[(n & 63) as usize] as char);
        } else {
            out.push('=');
        }
        i += 3;
    }
    out
}

/// Decodes a standard Base64 string, ignoring whitespace.
fn base64_decode(input: &str) -> Result<Vec<u8>, String> {
    const DEC: [i16; 256] = {
        let mut t = [-1i16; 256];
        let mut i = 0;
        while i < 64 {
            let c = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
                .as_bytes()[i];
            t[c as usize] = i as i16;
            i += 1;
        }
        t
    };
    let clean: Vec<u8> = input.bytes().filter(|b| !b.is_ascii_whitespace()).collect();
    let mut out = Vec::new();
    let mut i = 0;
    while i < clean.len() {
        if i + 4 > clean.len() {
            return Err("invalid base64 length".to_string());
        }
        let mut n: u32 = 0;
        let mut pad = 0;
        for j in 0..4 {
            let c = clean[i + j];
            if c == b'=' {
                pad += 1;
                continue;
            }
            let v = DEC[c as usize];
            if v < 0 {
                return Err(format!("invalid base64 character: {}", c as char));
            }
            n = (n << 6) | v as u32;
        }
        out.push(((n >> 16) & 0xff) as u8);
        if pad < 2 {
            out.push(((n >> 8) & 0xff) as u8);
        }
        if pad < 1 {
            out.push((n & 0xff) as u8);
        }
        i += 4;
    }
    Ok(out)
}

/// FNV-1a 64-bit hash (non-cryptographic) for content fingerprinting.
fn fnv1a_64(input: &str) -> u64 {
    let mut hash: u64 = 0xcbf29ce484222325;
    for b in input.bytes() {
        hash ^= b as u64;
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

fn usage() -> String {
    "usage:\n  devkit base64 encode <text>\n  devkit base64 decode <text>\n  devkit hash <text>"
        .to_string()
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.len() < 2 {
        eprintln!("{}", usage());
        process::exit(2);
    }

    match args[0].as_str() {
        "base64" => match args[1].as_str() {
            "encode" => {
                let joined = args[2..].join(" ");
                println!("{}", base64_encode(joined.as_bytes()));
            }
            "decode" => {
                let joined = args[2..].join(" ");
                match base64_decode(&joined) {
                    Ok(bytes) => {
                        let s = String::from_utf8_lossy(&bytes);
                        println!("{}", s);
                    }
                    Err(e) => {
                        eprintln!("error: {}", e);
                        process::exit(1);
                    }
                }
            }
            _ => {
                eprintln!("{}", usage());
                process::exit(2);
            }
        },
        "hash" => {
            let joined = args[1..].join(" ");
            println!("{:016x}", fnv1a_64(&joined));
        }
        _ => {
            eprintln!("{}", usage());
            process::exit(2);
        }
    }

    let _ = io::stdout().flush();
}
