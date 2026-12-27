# compresso

Compression algorithms beyond `valk.compress` in 100% safe, pure Valk — one dedicated namespace per algorithm, with zero external C dependencies and zero `@unsafe` blocks.

**[API Reference](docs/api.md) · [Full API](docs/api-full.md)**

## Install

Requires Valk 0.12.0 or newer.

```sh
vman install github.com/0xlorenz/compresso
```

## Namespaces

Import only the algorithm(s) you need:

| Namespace | Format / Specification | Highlights |
| :--- | :--- | :--- |
| `compresso.lz4` | LZ4 block & frame (v1.6.4) | Raw blocks, `.lz4` frames, dependent/independent blocks, xxHash32, skippable/concatenated frames, streaming `Compressor`/`Decompressor`, zero-alloc `_in` APIs |
| `compresso.snappy` | Google Snappy raw & framed (`.sz`) | Raw block & framing formats, CRC-32C masked checksums, streaming `Compressor`/`Decompressor`, zero-alloc `decompress_in` |
| `compresso.brotli` | Brotli (RFC 7932) | Full RFC 7932 decoder & encoder including the 122 KiB static dictionary, all 121 transforms, context maps, and block switching |
| `compresso.lzma` | LZMA1 (`.lzma` / raw) & LZMA2 | Adaptive range coder, `.lzma` alone format, raw LZMA1 streams, and chunked LZMA2 streams |
| `compresso.xz` | XZ container (v1.1.0, `.xz`) | LZMA2 blocks, CRC-32 / CRC-64 (ECMA-182) / SHA-256 / None checks, Delta & x86 BCJ pre-filters, concatenated streams |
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

- **100% safe Valk** — Zero `@unsafe` blocks and zero C bindings; safe bounds checking and `max_size` decompression-bomb guards on every decoder.
- **Low-allocation APIs** — Every algorithm accepts `local &[u8]` directly (zero-copy for `String`, `ByteBuffer`, slices, and stack arrays), provides `_into(data, io.Writer)` fast-pathing `ByteBuffer`, reuses per-thread workspaces, and offers stack-only zero-allocation `_in` variants for block codecs (`lz4.compress_block_in`, `lz4.decompress_block_in`, `snappy.compress_in`, `snappy.decompress_in`, `lzo.compress_in`, `lzo.decompress_in`).
- **SIMD & fast tables** — Uses safe Valk SIMD (`$load[u8x16]`/`$store`/`$mask_bits`) for 16-byte match extension and wildcard copies, slicing-by-8 CRC-32C/CRC-64, 10-bit packed Huffman lookup tables, and linear-time O(n) cyclic SA-IS for bzip2 BWT.
- **Streaming & reusable handles** — `lz4.Compressor` / `lz4.Decompressor` and `snappy.Compressor` / `snappy.Decompressor` implement `io.Writer` / `io.Reader` with `reset()` for buffer reuse.
- **Typed errors** — Every namespace exposes `Error` (`invalid_input`, `checksum`, `truncated`, `too_large`, `unsupported`, `io(io.IoError)`).
- **Interoperability verified** — Tested bidirectionally against `liblz4`, `libsnappy`, `liblzo2`, `bzip2`, `xz`, `lzma`, and `brotli`.

<details>
<summary><strong>Benchmarks</strong></summary>

In-memory round-trip on 2.0 MiB of Valk source + docs (`valk build --release`, 100% safe Valk with 0 `@unsafe` blocks) vs. native C/C++ shared libraries and Go stdlib. Reproduce with `python3 bench/bench.py`.

| Algorithm | `compresso` Ratio | `compresso` Enc | `compresso` Dec | Reference | Ref Ratio | Ref Enc | Ref Dec |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| `lz4_block` | 32.3% | 869 MB/s | 2,756 MB/s | `liblz4` (C) | 29.2% | 897 MB/s | 5,946 MB/s |
| `lz4_block_in` (0-alloc) | 32.3% | **913 MB/s** | 4,066 MB/s | `liblz4` (C) | 29.2% | 897 MB/s | 5,946 MB/s |
| `lz4_frame` | 32.3% | 682 MB/s | 2,509 MB/s | — | — | — | — |
| `snappy_block` | 31.8% | 820 MB/s | 1,599 MB/s | `libsnappy` (C++) | 31.6% | 828 MB/s | 1,916 MB/s |
| `snappy_framed` | 31.8% | 627 MB/s | 915 MB/s | — | — | — | — |
| `lzo1x` | **29.1%** | 701 MB/s | **1,763 MB/s** | `liblzo2` (C) | 33.0% | 811 MB/s | 896 MB/s |
| `lzw_tiff` | 39.9% | **163 MB/s** | **265 MB/s** | Go `compress/lzw` | 39.9% | 129 MB/s | 188 MB/s |
| `deflate64_6` | 17.7% | 103 MB/s | 1,133 MB/s | — | — | — | — |
| `brotli_4` | 4.2% | **1,668 MB/s** | **3,523 MB/s** | `libbrotli` (C, q=4) | 3.1% | 653 MB/s | 2,770 MB/s |
| `bzip2_9` | 7.3% | **27.5 MB/s** | **108.5 MB/s** | `libbz2` (C, -9) | 7.3% | 21.7 MB/s | 82.8 MB/s |
| `bzip2_9` (Go ref) | — | — | — | Go `compress/bzip2` | 7.3% | n/a | 70.7 MB/s |
| `lzma_3` | 3.2% | **403 MB/s** | 676 MB/s | `liblzma` (C, -3) | 2.8% | 92 MB/s | 1,227 MB/s |
| `xz_3` | 3.4% | **326 MB/s** | 559 MB/s | `liblzma/xz` (C, -3) | 2.8% | 99 MB/s | 1,295 MB/s |

</details>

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
