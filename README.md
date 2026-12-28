# compresso

Compression algorithms beyond `valk.compress` in pure Valk — one dedicated namespace per algorithm, with zero external C dependencies.

**[API Reference](docs/api.md) · [Full API](docs/api-full.md)**

## Install

Requires Valk 0.12.3 or newer.

```sh
vman install github.com/0xlorenz/compresso
```

## Namespaces

Import only the algorithm(s) you need:

| Namespace | Format / Specification | Highlights |
| :--- | :--- | :--- |
| `compresso.lz4` | LZ4 block & frame (v1.6.4) | Raw blocks, `.lz4` frames, dependent/independent blocks, preset dictionaries & `DictID`, xxHash32, skippable/concatenated frames, streaming `Compressor`/`Decompressor`, zero-alloc `_in` APIs |
| `compresso.snappy` | Google Snappy raw & framed (`.sz`) | Raw block & framing formats, CRC-32C masked checksums, streaming `Compressor`/`Decompressor`, zero-alloc `decompress_in` |
| `compresso.brotli` | Brotli (RFC 7932 + Large Window) | Full RFC 7932 decoder & encoder including the 122 KiB static dictionary, all 121 transforms, context maps, block switching, and Large Window (`WBITS` up to 30) decoding |
| `compresso.lzma` | LZMA1 (`.lzma` / raw) & LZMA2 | Adaptive range coder, `.lzma` alone format, raw LZMA1 streams, and chunked LZMA2 streams |
| `compresso.xz` | XZ container (v1.1.0, `.xz`) | LZMA2 blocks, CRC-32 / CRC-64 (ECMA-182) / SHA-256 / None checks, Delta & x86/ARM/ARMThumb/ARM64/RISC-V BCJ pre-filters, concatenated streams |
| `compresso.bzip2` | bzip2 (`.bz2`) | RLE1, O(n log n) BWT, MTF/RLE2, multi-table Huffman with 9-bit lookup tables, MSB CRC-32, concatenated streams |
| `compresso.lzw` | LZW (GIF / TIFF / PDF) | Configurable LSB/MSB bit order, 2–8 bit literal widths, `early_change` presets (`gif_options`, `tiff_options`, `pdf_options`) |
| `compresso.lzo` | LZO1X (Linux kernel / miniLZO) | LZO1X-1 encoder & full LZO1X decoder across M1/M2/M3/M4 matches, zero-alloc `decompress_in` |
| `compresso.deflate64` | Deflate64 / Enhanced Deflate (ZIP method 9) | 64 KiB sliding window, distance codes 30–31, 16-bit extended length code 285, stored/fixed/dynamic Huffman |

## Quick start

```v
use compresso.lz4
use compresso.brotli
use compresso.xz
use compresso.bzip2

// LZ4 frame (compatible with `lz4` CLI)
let z = lz4.compress("hello world! hello world!")
let orig = lz4.decompress(z) ! panic(E.to_string())

// Brotli (RFC 7932, compatible with `brotli` CLI and browsers)
let br = brotli.compress("<html><body>Hello compresso!</body></html>")
let html = brotli.decompress(br) ! panic(E.to_string())

// XZ with SHA-256 integrity check (compatible with `xz` CLI)
let archive = xz.compress(payload, xz.Options { check: xz.Check.sha256 }) ! panic(E.to_string())
let unpacked = xz.decompress(archive, 16 * 1024 * 1024) ! panic(E.to_string())

// bzip2 (compatible with `bzip2` CLI)
let bz = bzip2.compress(payload, 9)
let out = bzip2.decompress(bz) ! panic(E.to_string())
```

## Design & Performance

- **Safe by default** — Zero C bindings, bounds-proven hot loops, and `max_size` decompression-bomb guards on every decoder (`@unsafe` is used only in the LZ4 block decode fastloop for pointer stepping).
- **Low-allocation APIs** — Every algorithm accepts `local &[u8]` directly (zero-copy for `String`, `ByteBuffer`, slices, and stack arrays), provides `_into(data, io.Writer)` fast-pathing `ByteBuffer`, reuses per-thread workspaces, and offers stack-only zero-allocation `_in` variants for block codecs (`lz4.compress_block_in`, `lz4.decompress_block_in`, `snappy.compress_in`, `snappy.decompress_in`, `lzo.compress_in`, `lzo.decompress_in`).
- **SIMD & fast tables** — Uses safe Valk SIMD (`$load[u8x16]`/`$store`/`$mask_bits`) for 16-byte match extension and wildcard copies, slicing-by-8 CRC-32C/CRC-64, 10-bit packed Huffman lookup tables, and linear-time O(n) cyclic SA-IS for bzip2 BWT.
- **Streaming & reusable handles** — `lz4.Compressor` / `lz4.Decompressor` and `snappy.Compressor` / `snappy.Decompressor` implement `io.Writer` / `io.Reader` with `reset()` for buffer reuse.
- **Typed errors** — Every namespace exposes `Error` (`invalid_input`, `checksum`, `truncated`, `too_large`, `unsupported`, `io(io.IoError)`).
- **Interoperability verified** — Tested bidirectionally against `liblz4`, `libsnappy`, `liblzo2`, `bzip2`, `xz`, `lzma`, and `brotli`.

## Benchmarks

| Algorithm | Implementation | Ratio | Encode | Decode |
| :--- | :--- | :---: | :---: | :---: |
| **LZ4** | **compresso (Valk)** | 30.0% | **962 MB/s** | 6,949 MB/s |
| | `liblz4` (C) | 29.3% | 906 MB/s | 7,044 MB/s |
| | `lz4_flex` (Rust) | 30.0% | 912 MB/s | 7,033 MB/s |
| | `pierrec/lz4` (Go) | **28.1%** | 880 MB/s | **7,810 MB/s** |
| **Snappy** | **compresso (Valk)** | 31.5% | 908 MB/s | **2,515 MB/s** |
| | `libsnappy` (C++) | **31.3%** | 882 MB/s | 2,060 MB/s |
| | `snap` (Rust) | 31.5% | 912 MB/s | 2,506 MB/s |
| | `golang/snappy` (Go) | 31.5% | **938 MB/s** | 1,961 MB/s |
| **LZO** | **compresso (Valk)** | **29.2%** | 762 MB/s | **1,865 MB/s** |
| | `liblzo2` (C) | 32.6% | **856 MB/s** | 937 MB/s |
| **LZW** | **compresso (Valk)** | 39.0% | **163 MB/s** | 245 MB/s |
| | `weezl` (Rust) | 39.1% | 101 MB/s | **541 MB/s** |
| | `compress/lzw` (Go) | 39.0% | 137 MB/s | 215 MB/s |
| **Deflate64** | **compresso (Valk)** | 17.8% | 108 MB/s | 1,163 MB/s |
| **Brotli** | **compresso (Valk)** | 4.8% | **1,573 MB/s** | 3,005 MB/s |
| | `libbrotli` (C) | 3.6% | 492 MB/s | 3,020 MB/s |
| | `brotli` (Rust) | 3.7% | 403 MB/s | **4,282 MB/s** |
| | `andybalholm/brotli` (Go) | **3.6%** | 279 MB/s | 1,177 MB/s |
| **bzip2** | **compresso (Valk)** | 7.7% | **27.1 MB/s** | **110.3 MB/s** |
| | `libbz2` (C) | 7.7% | 22.6 MB/s | 94.1 MB/s |
| | `bzip2-rs` (Rust) | 7.7% | — | 102.2 MB/s |
| | `compress/bzip2` (Go) | 7.7% | — | 81.9 MB/s |
| **LZMA** | **compresso (Valk)** | 3.7% | **420 MB/s** | 1,035 MB/s |
| | `liblzma` (C) | **3.2%** | 76 MB/s | **1,190 MB/s** |
| | `lzma-rust2` (Rust) | **3.2%** | 100 MB/s | 996 MB/s |
| | `ulikunitz/xz` (Go) | 6.0% | 48 MB/s | 256 MB/s |
| **XZ** | **compresso (Valk)** | 3.7% | **411 MB/s** | 992 MB/s |
| | `liblzma` (C) | **3.2%** | 96 MB/s | **1,286 MB/s** |
| | `lzma-rust2` (Rust) | **3.2%** | 76 MB/s | 384 MB/s |
| | `ulikunitz/xz` (Go) | 6.0% | 56 MB/s | 227 MB/s |

## Development

```sh
make lint                 # Lint with --deny-warnings
make test                 # Run unit and CLI interoperability tests
make example              # Run the example across all 9 namespaces
make docs                 # Regenerate docs/api.md and docs/api-full.md
python3 bench/bench.py    # Run release benchmarks vs. C/C++/Go
```

## License

[MIT](LICENSE).
