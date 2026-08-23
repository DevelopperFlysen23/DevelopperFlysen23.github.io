---
title: Field-Upgradable Firmware with Signed Images
date: 2024-05-28
---

# Field-Upgradable Firmware with Signed Images

Devices deployed in the field must accept updates, but an unprotected update
path is a security liability. This post outlines a bootloader that verifies a
cryptographic signature before accepting an image.

## Threat model

We assume an attacker can intercept the update channel but cannot forge a
signature without the private key. The device stores only the public key.

## Image layout

Each update image contains three regions: a header, the payload, and a
signature over the header and payload.

```c
struct image_header {
    uint32_t magic;
    uint32_t length;
    uint8_t  version[4];
};
```

## Verification flow

The bootloader follows a strict sequence before handing control to the image.

1. Validate the magic and length fields.
2. Compute the digest of header plus payload.
3. Verify the signature against the stored public key.
4. Only then mark the slot active and jump.

## Rollback protection

We store the last accepted version and refuse any image whose version is
lower. This prevents an attacker from downgrading to a known-vulnerable build.
See the [specification](https://example.com/bootloader-spec) for details.
