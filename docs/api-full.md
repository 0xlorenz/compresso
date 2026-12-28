
# Documentation

Namespaces: [brotli](#brotli) | [bzip2](#bzip2) | [deflate64](#deflate64) | [lz4](#lz4) | [lzma](#lzma) | [lzo](#lzo) | [lzw](#lzw) | [snappy](#snappy) | [xz](#xz)

---

# brotli

## Functions for 'brotli'

```js
// Compresses `data` into the Brotli (RFC 7932) format.
+ fn compress(data: local &[u8], options: ?Options (null)) String
// Compresses `data` into the Brotli (RFC 7932) format written to `out` and returns bytes written.
+ fn compress_into(data: local &[u8], out: Writer, options: ?Options (null)) uint !io:IoError
// Decompresses a Brotli (RFC 7932) stream.
+ fn decompress(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses a Brotli (RFC 7932) stream into `out` and returns the number of bytes written.
+ fn decompress_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
```

### compress

Compresses `data` into the Brotli (RFC 7932) format.

### compress_into

Compresses `data` into the Brotli (RFC 7932) format written to `out` and returns bytes written.

### decompress

Decompresses a Brotli (RFC 7932) stream.

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_into

Decompresses a Brotli (RFC 7932) stream into `out` and returns the number of bytes written.

## Classes for 'brotli'

```js
// Error returned when Brotli compression or decompression fails.
+ union Error {
    invalid_input
    checksum
    truncated
    too_large
    unsupported
    io(IoError) $auto

    + fn to_string() String
}
```

### Error

Error returned when Brotli compression or decompression fails.

```js
// Options controlling Brotli compression.
+ struct Options {
    // Log2 sliding window size `10..24` (default `22`, i.e. 4 MiB window).
    + lgwin: uint
    // Compression effort `0..11` (default `4`; `0` stores uncompressed meta-blocks).
    + quality: uint
}
```

### Options

Options controlling Brotli compression.

#### lgwin

Log2 sliding window size `10..24` (default `22`, i.e. 4 MiB window).

#### quality

Compression effort `0..11` (default `4`; `0` stores uncompressed meta-blocks).

# bzip2

## Functions for 'bzip2'

```js
// Compresses `data` into the bzip2 (`.bz2`) format.
+ fn compress(data: local &[u8], level: uint (9)) String
// Compresses `data` into the bzip2 (`.bz2`) format written to `out` and returns bytes written.
+ fn compress_into(data: local &[u8], out: Writer, level: uint (9)) uint !io:IoError
// Computes the bzip2 MSB-first CRC-32 checksum of `data`.
+ fn crc32(data: local &[u8]) u32
// Decompresses a bzip2 (`.bz2`) stream (including concatenated streams).
+ fn decompress(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses a bzip2 (`.bz2`) stream into `out` and returns the number of bytes written.
+ fn decompress_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
```

### compress

Compresses `data` into the bzip2 (`.bz2`) format.

`level` ranges from `1` (100 KiB blocks) to `9` (900 KiB blocks; default `9`).

### compress_into

Compresses `data` into the bzip2 (`.bz2`) format written to `out` and returns bytes written.

### crc32

Computes the bzip2 MSB-first CRC-32 checksum of `data`.

### decompress

Decompresses a bzip2 (`.bz2`) stream (including concatenated streams).

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_into

Decompresses a bzip2 (`.bz2`) stream into `out` and returns the number of bytes written.

## Classes for 'bzip2'

```js
// Error returned when bzip2 compression or decompression fails.
+ union Error {
    invalid_input
    checksum
    truncated
    too_large
    unsupported
    io(IoError) $auto

    + fn to_string() String
}
```

### Error

Error returned when bzip2 compression or decompression fails.

# deflate64

## Functions for 'deflate64'

```js
// Compresses `data` into the raw Deflate64 (Enhanced Deflate / ZIP method 9) format.
+ fn compress(data: local &[u8], level: uint (6)) String
// Compresses `data` into raw Deflate64 written to `out` and returns the bytes written.
+ fn compress_into(data: local &[u8], out: Writer, level: uint (6)) uint !io:IoError
// Decompresses a raw Deflate64 (Enhanced Deflate / ZIP method 9) stream.
+ fn decompress(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses a raw Deflate64 stream into `out` and returns the number of bytes written.
+ fn decompress_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
```

### compress

Compresses `data` into the raw Deflate64 (Enhanced Deflate / ZIP method 9) format.

`level` ranges from `0` (stored) to `9` (best compression; default `6`).

### compress_into

Compresses `data` into raw Deflate64 written to `out` and returns the bytes written.

### decompress

Decompresses a raw Deflate64 (Enhanced Deflate / ZIP method 9) stream.

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_into

Decompresses a raw Deflate64 stream into `out` and returns the number of bytes written.

## Classes for 'deflate64'

```js
// Error returned when Deflate64 compression or decompression fails.
+ union Error {
    invalid_input
    checksum
    truncated
    too_large
    unsupported
    io(IoError) $auto

    + fn to_string() String
}
```

### Error

Error returned when Deflate64 compression or decompression fails.

# lz4

## Enums for 'lz4'

```js
// Maximum uncompressed block size for LZ4 frames.
+ enum BlockMaxSize { kb64, kb256, mb1, mb4 }
```

### BlockMaxSize

Maximum uncompressed block size for LZ4 frames.

## Functions for 'lz4'

```js
// Compresses `data` into the standard LZ4 frame format (`.lz4`).
+ fn compress(data: local &[u8], options: ?FrameOptions (null)) String
// Compresses `data` into a raw LZ4 block (without a frame header or checksum).
+ fn compress_block(data: local &[u8]) String
// Compresses `data` into a raw LZ4 block directly inside `dst` with zero heap allocation, returning the number of bytes written.
+ fn compress_block_in(data: local &[u8], dst: local mut &[u8]) uint !Error
// Compresses `data` into a raw LZ4 block written to `out` and returns the bytes written.
+ fn compress_block_into(data: local &[u8], out: Writer) uint !io:IoError
// Compresses `data` into a raw LZ4 block using up to the last 64 KiB of `dict` as a preset dictionary.
+ fn compress_block_with_dict(data: local &[u8], dict: local &[u8]) String
// Compresses `data` into a raw LZ4 block inside `dst` using up to the last 64 KiB of `dict` as a preset dictionary, returning the number of compressed bytes written.
+ fn compress_block_with_dict_in(data: local &[u8], dict: local &[u8], dst: local mut &[u8]) uint !Error
// Compresses `data` into the standard LZ4 frame format written to `out` and returns bytes written.
+ fn compress_into(data: local &[u8], out: Writer, options: ?FrameOptions (null)) uint !io:IoError
// Compresses `data` into an LZ4 frame using up to the last 64 KiB of `dict` as a preset dictionary.
+ fn compress_with_dict(data: local &[u8], dict: local &[u8], options: ?FrameOptions (null)) String
// Compresses `data` into an LZ4 frame written to `out` using a preset dictionary.
+ fn compress_with_dict_into(data: local &[u8], dict: local &[u8], out: Writer, options: ?FrameOptions (null)) uint !io:IoError
// Decompresses one or more concatenated LZ4 frames (`.lz4`), skipping skippable frames.
+ fn decompress(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses a raw LZ4 block.
+ fn decompress_block(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses a raw LZ4 block directly into `dst` with zero heap allocation, returning bytes written.
+ fn decompress_block_in(data: local &[u8], dst: local mut &[u8]) uint !Error
// Decompresses a raw LZ4 block into `out` and returns the bytes written.
+ fn decompress_block_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
// Decompresses a raw LZ4 block using up to the last 64 KiB of `dict` as a preset dictionary.
+ fn decompress_block_with_dict(data: local &[u8], dict: local &[u8], max_size: uint (0)) String !Error
// Decompresses a raw LZ4 block into `dst` using up to the last 64 KiB of `dict` as a preset dictionary, returning the number of decompressed bytes written.
+ fn decompress_block_with_dict_in(data: local &[u8], dict: local &[u8], dst: local mut &[u8]) uint !Error
// Decompresses LZ4 frame data into `out` and returns the number of decompressed bytes written.
+ fn decompress_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
// Decompresses one or more concatenated LZ4 frames using up to the last 64 KiB of `dict` as a preset dictionary.
+ fn decompress_with_dict(data: local &[u8], dict: local &[u8], max_size: uint (0)) String !Error
// Decompresses LZ4 frame data into `out` using a preset dictionary and returns the decompressed bytes written.
+ fn decompress_with_dict_into(data: local &[u8], dict: local &[u8], out: Writer, max_size: uint (0)) uint !Error
// Returns the worst-case LZ4 block size for an input of `input_size` bytes.
+ fn max_compressed_size(input_size: uint) uint
// Computes the 32-bit xxHash (`XXH32`) of `data` with the given `seed` (default `0`).
+ fn xxh32(data: local &[u8], seed: u32 (0)) u32
```

### compress

Compresses `data` into the standard LZ4 frame format (`.lz4`).

### compress_block

Compresses `data` into a raw LZ4 block (without a frame header or checksum).

### compress_block_in

Compresses `data` into a raw LZ4 block directly inside `dst` with zero heap allocation,
returning the number of bytes written.

Throws `.too_large` if `dst` is too small to hold the compressed block.

### compress_block_into

Compresses `data` into a raw LZ4 block written to `out` and returns the bytes written.

### compress_block_with_dict

Compresses `data` into a raw LZ4 block using up to the last 64 KiB of `dict` as a preset dictionary.

### compress_block_with_dict_in

Compresses `data` into a raw LZ4 block inside `dst` using up to the last 64 KiB of `dict`
as a preset dictionary, returning the number of compressed bytes written.

### compress_into

Compresses `data` into the standard LZ4 frame format written to `out` and returns bytes written.

### compress_with_dict

Compresses `data` into an LZ4 frame using up to the last 64 KiB of `dict` as a preset dictionary.

### compress_with_dict_into

Compresses `data` into an LZ4 frame written to `out` using a preset dictionary.

### decompress

Decompresses one or more concatenated LZ4 frames (`.lz4`), skipping skippable frames.

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_block

Decompresses a raw LZ4 block.

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_block_in

Decompresses a raw LZ4 block directly into `dst` with zero heap allocation, returning bytes written.

Throws `.too_large` if the decompressed output exceeds `dst.length`.

### decompress_block_into

Decompresses a raw LZ4 block into `out` and returns the bytes written.

### decompress_block_with_dict

Decompresses a raw LZ4 block using up to the last 64 KiB of `dict` as a preset dictionary.

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_block_with_dict_in

Decompresses a raw LZ4 block into `dst` using up to the last 64 KiB of `dict` as a preset dictionary,
returning the number of decompressed bytes written.

### decompress_into

Decompresses LZ4 frame data into `out` and returns the number of decompressed bytes written.

### decompress_with_dict

Decompresses one or more concatenated LZ4 frames using up to the last 64 KiB of `dict` as a preset dictionary.

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_with_dict_into

Decompresses LZ4 frame data into `out` using a preset dictionary and returns the decompressed bytes written.

### max_compressed_size

Returns the worst-case LZ4 block size for an input of `input_size` bytes.

### xxh32

Computes the 32-bit xxHash (`XXH32`) of `data` with the given `seed` (default `0`).

## Classes for 'lz4'

```js
// Streaming LZ4 frame compressor implementing `io.Writer`.
+ class Compressor is Writer {
    // Flushes any buffered data and writes the LZ4 frame end mark and optional content checksum.
    + fn close() void !io:IoError
    // Creates a new streaming LZ4 frame compressor writing to `out`.
    + static fn new(out: Writer, options: ?FrameOptions (null)) Compressor
    // Resets the compressor to write a new LZ4 frame to `out`, reusing internal buffers.
    + fn reset(out: Writer, options: ?FrameOptions (null)) void
    // Writes `data` into the LZ4 frame stream and returns `data.length`.
    + fn write(data: local &[u8]) uint !io:IoError
}
```

### Compressor

Streaming LZ4 frame compressor implementing `io.Writer`.

Always call `close()` after the last `write()` to flush buffered data and emit the end mark
and optional content checksum. Call `reset()` to reuse internal buffers for a new stream.

#### close

Flushes any buffered data and writes the LZ4 frame end mark and optional content checksum.

#### new

Creates a new streaming LZ4 frame compressor writing to `out`.

#### reset

Resets the compressor to write a new LZ4 frame to `out`, reusing internal buffers.

#### write

Writes `data` into the LZ4 frame stream and returns `data.length`.

```js
// Streaming LZ4 frame decompressor implementing `io.Reader` in O(block_size) memory.
+ class Decompressor is Reader {
    // Creates a new streaming LZ4 frame decompressor reading from `source`.
    + static fn new(source: Reader) Decompressor
    // Reads decompressed bytes into `buf`, returning `0` at end of stream.
    + fn read(buf: local mut &[u8]) uint !io:IoError
    // Resets the decompressor to read a new stream from `source`, reusing internal buffers.
    + fn reset(source: Reader) void
}
```

### Decompressor

Streaming LZ4 frame decompressor implementing `io.Reader` in O(block_size) memory.

Call `reset()` to reuse internal buffers for a new stream.

#### new

Creates a new streaming LZ4 frame decompressor reading from `source`.

#### read

Reads decompressed bytes into `buf`, returning `0` at end of stream.

#### reset

Resets the decompressor to read a new stream from `source`, reusing internal buffers.

```js
// Error returned when LZ4 compression or decompression fails.
+ union Error {
    invalid_input
    checksum
    truncated
    too_large
    unsupported
    io(IoError) $auto

    + fn to_string() String
}
```

### Error

Error returned when LZ4 compression or decompression fails.

```js
// Options controlling LZ4 frame encoding.
+ struct FrameOptions {
    // Include a 4-byte xxHash32 checksum after each block (default `false`).
    + block_checksum: bool
    // Whether blocks are independent (default `true`).
    + block_independent: bool
    // Maximum uncompressed size of each block (default `mb4`).
    + block_max_size: BlockMaxSize
    // Include a 4-byte xxHash32 content checksum after the end mark (default `true`).
    + content_checksum: bool
    // Write the uncompressed content size in the frame header when known (default `true`).
    + content_size: bool
    // Optional 32-bit dictionary identifier written into the frame header (`FLG` bit 0).
    + dict_id: ?u32
}
```

### FrameOptions

Options controlling LZ4 frame encoding.

#### block_checksum

Include a 4-byte xxHash32 checksum after each block (default `false`).

#### block_independent

Whether blocks are independent (default `true`).

#### block_max_size

Maximum uncompressed size of each block (default `mb4`).

#### content_checksum

Include a 4-byte xxHash32 content checksum after the end mark (default `true`).

#### content_size

Write the uncompressed content size in the frame header when known (default `true`).

#### dict_id

Optional 32-bit dictionary identifier written into the frame header (`FLG` bit 0).

```js
// Streaming 32-bit xxHash (`XXH32`) state.
+ class XxHash32 {
    // Returns the current 32-bit digest without altering the hasher state.
    + fn digest() u32
    // Creates a new streaming xxHash32 hasher with `seed` (default `0`).
    + static fn new(seed: u32 (0)) XxHash32
    // Resets the hasher to `seed`.
    + fn reset(seed: u32 (0)) void
    // Feeds `data` into the running hash.
    + fn update(data: local &[u8]) void
}
```

### XxHash32

Streaming 32-bit xxHash (`XXH32`) state.

#### digest

Returns the current 32-bit digest without altering the hasher state.

#### new

Creates a new streaming xxHash32 hasher with `seed` (default `0`).

#### reset

Resets the hasher to `seed`.

#### update

Feeds `data` into the running hash.

# lzma

## Functions for 'lzma'

```js
// Compresses `data` into the `.lzma` (LZMA-Alone 13-byte header) format.
+ fn compress(data: local &[u8], options: ?Options (null)) String !Error
// Compresses `data` into the `.lzma` format written to `out` and returns bytes written.
+ fn compress_into(data: local &[u8], out: Writer, options: ?Options (null)) uint !Error
// Compresses `data` into a raw LZMA2 stream.
+ fn compress_lzma2(data: local &[u8], options: ?Options (null)) String !Error
// Compresses `data` into a raw LZMA2 stream written to `out` and returns bytes written.
+ fn compress_lzma2_into(data: local &[u8], out: Writer, options: ?Options (null)) uint !Error
// Compresses `data` into a raw LZMA1 stream (no header), terminated by an end-of-stream marker.
+ fn compress_raw(data: local &[u8], options: ?Options (null)) String !Error
// Decompresses a `.lzma` (LZMA-Alone) stream.
+ fn decompress(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses a `.lzma` stream into `out` and returns the number of decompressed bytes written.
+ fn decompress_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
// Decompresses a raw LZMA2 stream using the given `dict_size` (default `1 MiB`).
+ fn decompress_lzma2(data: local &[u8], dict_size: u32 (1048576), max_size: uint (0)) String !Error
// Decompresses a raw LZMA2 stream into `out` and returns the number of bytes written.
+ fn decompress_lzma2_into(data: local &[u8], out: Writer, dict_size: u32 (1048576), max_size: uint (0)) uint !Error
// Decompresses a raw LZMA1 stream given its encoded `props` byte, `dict_size`, and optional `uncompressed_size`.
+ fn decompress_raw(data: local &[u8], props: u8, dict_size: u32, uncompressed_size: ?uint (null), max_size: uint (0)) String !Error
// Decodes an LZMA2 dictionary size property byte (`0..40`) into bytes.
+ fn dict_size_from_prop(prop: u8) u32 !Error
// Encodes a dictionary size in bytes into the smallest LZMA2 property byte (`0..40`) that fits it.
+ fn dict_size_to_prop(dict_size: u32) u8
```

### compress

Compresses `data` into the `.lzma` (LZMA-Alone 13-byte header) format.

### compress_into

Compresses `data` into the `.lzma` format written to `out` and returns bytes written.

### compress_lzma2

Compresses `data` into a raw LZMA2 stream.

### compress_lzma2_into

Compresses `data` into a raw LZMA2 stream written to `out` and returns bytes written.

### compress_raw

Compresses `data` into a raw LZMA1 stream (no header), terminated by an end-of-stream marker.

### decompress

Decompresses a `.lzma` (LZMA-Alone) stream.

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_into

Decompresses a `.lzma` stream into `out` and returns the number of decompressed bytes written.

### decompress_lzma2

Decompresses a raw LZMA2 stream using the given `dict_size` (default `1 MiB`).

### decompress_lzma2_into

Decompresses a raw LZMA2 stream into `out` and returns the number of bytes written.

### decompress_raw

Decompresses a raw LZMA1 stream given its encoded `props` byte, `dict_size`, and optional `uncompressed_size`.

### dict_size_from_prop

Decodes an LZMA2 dictionary size property byte (`0..40`) into bytes.

### dict_size_to_prop

Encodes a dictionary size in bytes into the smallest LZMA2 property byte (`0..40`) that fits it.

## Classes for 'lzma'

```js
// Error returned when LZMA or LZMA2 compression or decompression fails.
+ union Error {
    invalid_input
    checksum
    truncated
    too_large
    unsupported
    io(IoError) $auto

    + fn to_string() String
}
```

### Error

Error returned when LZMA or LZMA2 compression or decompression fails.

```js
// Options controlling LZMA and LZMA2 encoding.
+ struct Options {
    // Dictionary size in bytes (default `1 MiB`).
    + dict_size: u32
    // Number of literal context bits, `0..8` (default `3`; for LZMA2 `lc + lp <= 4`).
    + lc: u8
    // Compression effort `0..6` (default `3`; `0` emits uncompressed LZMA2 chunks / fast LZMA1).
    + level: uint
    // Number of literal position bits, `0..4` (default `0`).
    + lp: u8
    // Number of position bits, `0..4` (default `2`).
    + pb: u8
}
```

### Options

Options controlling LZMA and LZMA2 encoding.

#### dict_size

Dictionary size in bytes (default `1 MiB`).

#### lc

Number of literal context bits, `0..8` (default `3`; for LZMA2 `lc + lp <= 4`).

#### level

Compression effort `0..6` (default `3`; `0` emits uncompressed LZMA2 chunks / fast LZMA1).

#### lp

Number of literal position bits, `0..4` (default `0`).

#### pb

Number of position bits, `0..4` (default `2`).

# lzo

## Functions for 'lzo'

```js
// Compresses `data` using LZO1X-1.
+ fn compress(data: local &[u8]) String
// Compresses `data` using LZO1X-1 directly into `dst` with zero heap allocation, returning bytes written.
+ fn compress_in(data: local &[u8], dst: local mut &[u8]) uint !Error
// Compresses `data` using LZO1X-1 into `out` and returns the number of compressed bytes written.
+ fn compress_into(data: local &[u8], out: Writer) uint !io:IoError
// Decompresses an LZO1X stream.
+ fn decompress(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses an LZO1X stream directly into `dst` with zero heap allocation, returning bytes written.
+ fn decompress_in(data: local &[u8], dst: local mut &[u8]) uint !Error
// Decompresses an LZO1X stream into `out` and returns the number of decompressed bytes written.
+ fn decompress_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
// Returns the worst-case LZO1X compressed size for an input of `input_size` bytes.
+ fn max_compressed_size(input_size: uint) uint
```

### compress

Compresses `data` using LZO1X-1.

### compress_in

Compresses `data` using LZO1X-1 directly into `dst` with zero heap allocation, returning bytes written.

Throws `.too_large` if `dst` is too small.

### compress_into

Compresses `data` using LZO1X-1 into `out` and returns the number of compressed bytes written.

### decompress

Decompresses an LZO1X stream.

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_in

Decompresses an LZO1X stream directly into `dst` with zero heap allocation, returning bytes written.

Throws `.too_large` if the decompressed output exceeds `dst.length`.

### decompress_into

Decompresses an LZO1X stream into `out` and returns the number of decompressed bytes written.

### max_compressed_size

Returns the worst-case LZO1X compressed size for an input of `input_size` bytes.

## Classes for 'lzo'

```js
// Error returned when LZO1X compression or decompression fails.
+ union Error {
    invalid_input
    checksum
    truncated
    too_large
    unsupported
    io(IoError) $auto

    + fn to_string() String
}
```

### Error

Error returned when LZO1X compression or decompression fails.

# lzw

## Enums for 'lzw'

```js
// Bit-packing order for LZW codes.
+ enum Order { lsb, msb }
```

### Order

Bit-packing order for LZW codes.

## Functions for 'lzw'

```js
// Compresses `data` using LZW with the given `options` (defaults to GIF: LSB-first, 8-bit, 12-bit max).
+ fn compress(data: local &[u8], options: ?Options (null)) String !Error
// Compresses `data` using LZW into `out` and returns the number of compressed bytes written.
+ fn compress_into(data: local &[u8], out: Writer, options: ?Options (null)) uint !Error
// Decompresses an LZW stream using `options` (defaults to GIF: LSB-first, 8-bit, 12-bit max).
+ fn decompress(data: local &[u8], options: ?Options (null), max_size: uint (0)) String !Error
// Decompresses an LZW stream into `out` and returns the number of decompressed bytes written.
+ fn decompress_into(data: local &[u8], out: Writer, options: ?Options (null), max_size: uint (0)) uint !Error
// Returns standard GIF LZW options (LSB-first, `early_change = false`, 12-bit max).
+ fn gif_options(lit_width: u8 (8)) Options
// Returns standard PDF LZWDecode options (MSB-first, 8-bit literals, `early_change = true`, 12-bit max).
+ fn pdf_options() Options
// Returns standard TIFF LZW options (MSB-first, 8-bit literals, `early_change = true`, 12-bit max).
+ fn tiff_options() Options
```

### compress

Compresses `data` using LZW with the given `options` (defaults to GIF: LSB-first, 8-bit, 12-bit max).

Throws `.invalid_input` if `options` are invalid or an input byte exceeds `(1 << lit_width) - 1`.

### compress_into

Compresses `data` using LZW into `out` and returns the number of compressed bytes written.

### decompress

Decompresses an LZW stream using `options` (defaults to GIF: LSB-first, 8-bit, 12-bit max).

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_into

Decompresses an LZW stream into `out` and returns the number of decompressed bytes written.

### gif_options

Returns standard GIF LZW options (LSB-first, `early_change = false`, 12-bit max).

### pdf_options

Returns standard PDF LZWDecode options (MSB-first, 8-bit literals, `early_change = true`, 12-bit max).

### tiff_options

Returns standard TIFF LZW options (MSB-first, 8-bit literals, `early_change = true`, 12-bit max).

## Classes for 'lzw'

```js
// Error returned when LZW compression or decompression fails.
+ union Error {
    invalid_input
    checksum
    truncated
    too_large
    unsupported
    io(IoError) $auto

    + fn to_string() String
}
```

### Error

Error returned when LZW compression or decompression fails.

```js
// Configuration options for LZW encoding and decoding.
+ struct Options {
    // Increase code width one code earlier (default `false` for GIF; `true` for TIFF and PDF).
    + early_change: bool
    // Literal symbol width in bits, `2..8` (default `8`).
    + lit_width: u8
    // Maximum code width in bits, up to `12` (default `12`).
    + max_bits: u8
    // Bit-packing order (default `lsb` for GIF).
    + order: Order
}
```

### Options

Configuration options for LZW encoding and decoding.

#### early_change

Increase code width one code earlier (default `false` for GIF; `true` for TIFF and PDF).

#### lit_width

Literal symbol width in bits, `2..8` (default `8`).

#### max_bits

Maximum code width in bits, up to `12` (default `12`).

#### order

Bit-packing order (default `lsb` for GIF).

# snappy

## Functions for 'snappy'

```js
// Compresses `data` into the raw Snappy block format.
+ fn compress(data: local &[u8]) String
// Compresses `data` into the Snappy framing format (`.sz`).
+ fn compress_framed(data: local &[u8]) String
// Compresses `data` into the Snappy framing format written to `out` and returns bytes written.
+ fn compress_framed_into(data: local &[u8], out: Writer) uint !io:IoError
// Compresses `data` into a raw Snappy block directly inside `dst` with zero heap allocation, returning the number of bytes written.
+ fn compress_in(data: local &[u8], dst: local mut &[u8]) uint !Error
// Compresses `data` into the raw Snappy block format written to `out` and returns bytes written.
+ fn compress_into(data: local &[u8], out: Writer) uint !io:IoError
// Computes the CRC-32C (Castagnoli) checksum of `data` using PCLMULQDQ when available, falling back to slicing-by-8 tables.
+ fn crc32c(data: local &[u8], crc: u32 (0)) u32
// Decompresses a raw Snappy block.
+ fn decompress(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses a Snappy framed stream (`.sz`).
+ fn decompress_framed(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses a Snappy framed stream into `out` and returns the number of bytes written.
+ fn decompress_framed_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
// Decompresses a raw Snappy block directly into `dst` with zero heap allocation, returning bytes written.
+ fn decompress_in(data: local &[u8], dst: local mut &[u8]) uint !Error
// Decompresses a raw Snappy block into `out` and returns the number of bytes written.
+ fn decompress_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
// Reads and returns the uncompressed length from a Snappy raw block header without decompressing.
+ fn decompressed_length(data: local &[u8]) uint !Error
// Computes the Snappy framing masked CRC-32C of `data`.
+ fn masked_crc32c(data: local &[u8]) u32
// Returns the worst-case Snappy raw block compressed size for `input_size` bytes.
+ fn max_compressed_size(input_size: uint) uint
```

### compress

Compresses `data` into the raw Snappy block format.

### compress_framed

Compresses `data` into the Snappy framing format (`.sz`).

### compress_framed_into

Compresses `data` into the Snappy framing format written to `out` and returns bytes written.

### compress_in

Compresses `data` into a raw Snappy block directly inside `dst` with zero heap allocation,
returning the number of bytes written.

Throws `.too_large` if `dst` is too small.

### compress_into

Compresses `data` into the raw Snappy block format written to `out` and returns bytes written.

### crc32c

Computes the CRC-32C (Castagnoli) checksum of `data` using PCLMULQDQ when available,
falling back to slicing-by-8 tables.

Pass the previous result as `crc` to compute a running checksum across chunks.

### decompress

Decompresses a raw Snappy block.

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_framed

Decompresses a Snappy framed stream (`.sz`).

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_framed_into

Decompresses a Snappy framed stream into `out` and returns the number of bytes written.

### decompress_in

Decompresses a raw Snappy block directly into `dst` with zero heap allocation, returning bytes written.

Throws `.too_large` if the decompressed output exceeds `dst.length`.

### decompress_into

Decompresses a raw Snappy block into `out` and returns the number of bytes written.

### decompressed_length

Reads and returns the uncompressed length from a Snappy raw block header without decompressing.

### masked_crc32c

Computes the Snappy framing masked CRC-32C of `data`.

### max_compressed_size

Returns the worst-case Snappy raw block compressed size for `input_size` bytes.

## Classes for 'snappy'

```js
// Streaming Snappy framed compressor implementing `io.Writer`.
+ class Compressor is Writer {
    // Flushes any remaining buffered data.
    + fn close() void !io:IoError
    // Creates a new streaming Snappy framed compressor writing to `out`.
    + static fn new(out: Writer) Compressor
    // Resets the compressor to write a new Snappy framed stream to `out`, reusing internal buffers.
    + fn reset(out: Writer) void
    // Writes `data` to the Snappy framed stream and returns `data.length`.
    + fn write(data: local &[u8]) uint !io:IoError
}
```

### Compressor

Streaming Snappy framed compressor implementing `io.Writer`.

Call `close()` after the last `write()` to flush buffered bytes.

#### close

Flushes any remaining buffered data.

#### new

Creates a new streaming Snappy framed compressor writing to `out`.

#### reset

Resets the compressor to write a new Snappy framed stream to `out`, reusing internal buffers.

#### write

Writes `data` to the Snappy framed stream and returns `data.length`.

```js
// Streaming Snappy framed decompressor implementing `io.Reader`.
+ class Decompressor is Reader {
    // Creates a new streaming Snappy framed decompressor reading from `source`.
    + static fn new(source: Reader) Decompressor
    // Reads decompressed bytes into `buf`, returning `0` at end of stream.
    + fn read(buf: local mut &[u8]) uint !io:IoError
    // Resets the decompressor to read a new stream from `source`, reusing internal buffers.
    + fn reset(source: Reader) void
}
```

### Decompressor

Streaming Snappy framed decompressor implementing `io.Reader`.

#### new

Creates a new streaming Snappy framed decompressor reading from `source`.

#### read

Reads decompressed bytes into `buf`, returning `0` at end of stream.

#### reset

Resets the decompressor to read a new stream from `source`, reusing internal buffers.

```js
// Error returned when Snappy compression or decompression fails.
+ union Error {
    invalid_input
    checksum
    truncated
    too_large
    unsupported
    io(IoError) $auto

    + fn to_string() String
}
```

### Error

Error returned when Snappy compression or decompression fails.

# xz

## Enums for 'xz'

```js
// Integrity check type stored in an `.xz` stream.
+ enum Check { none, crc32, crc64, sha256 }
```

### Check

Integrity check type stored in an `.xz` stream.

## Functions for 'xz'

```js
// Compresses `data` into the `.xz` container format (v1.1.0).
+ fn compress(data: local &[u8], options: ?Options (null)) String !Error
// Compresses `data` into the `.xz` format written to `out` and returns bytes written.
+ fn compress_into(data: local &[u8], out: Writer, options: ?Options (null)) uint !Error
// Computes the CRC-64 ECMA-182 checksum of `data` (used by `.xz` streams) using PCLMULQDQ when available, falling back to slicing-by-8 tables.
+ fn crc64(data: local &[u8], crc: u64 (0)) u64
// Decompresses an `.xz` stream (including concatenated streams, Delta/BCJ filters, and CRC32/CRC64/SHA-256 checks).
+ fn decompress(data: local &[u8], max_size: uint (0)) String !Error
// Decompresses an `.xz` stream into `out` and returns the number of decompressed bytes written.
+ fn decompress_into(data: local &[u8], out: Writer, max_size: uint (0)) uint !Error
```

### compress

Compresses `data` into the `.xz` container format (v1.1.0).

### compress_into

Compresses `data` into the `.xz` format written to `out` and returns bytes written.

### crc64

Computes the CRC-64 ECMA-182 checksum of `data` (used by `.xz` streams) using PCLMULQDQ
when available, falling back to slicing-by-8 tables.

Pass the previous result as `crc` to compute a running checksum across chunks.

### decompress

Decompresses an `.xz` stream (including concatenated streams, Delta/BCJ filters, and CRC32/CRC64/SHA-256 checks).

`max_size` limits the output in bytes (`0` means unlimited); set it for untrusted input.

### decompress_into

Decompresses an `.xz` stream into `out` and returns the number of decompressed bytes written.

## Classes for 'xz'

```js
// Error returned when XZ compression or decompression fails.
+ union Error {
    invalid_input
    checksum
    truncated
    too_large
    unsupported
    io(IoError) $auto

    + fn to_string() String
}
```

### Error

Error returned when XZ compression or decompression fails.

```js
// Options controlling `.xz` compression.
+ struct Options {
    // Integrity check algorithm (default `crc64`).
    + check: Check
    // LZMA2 dictionary size in bytes (default `1 MiB`).
    + dict_size: u32
    // Compression effort `0..6` (default `3`).
    + level: uint
}
```

### Options

Options controlling `.xz` compression.

#### check

Integrity check algorithm (default `crc64`).

#### dict_size

LZMA2 dictionary size in bytes (default `1 MiB`).

#### level

Compression effort `0..6` (default `3`).
