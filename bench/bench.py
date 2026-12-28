#!/usr/bin/env python3
import bz2
import ctypes
import glob
import lzma
import os
import subprocess
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build_corpus(target_bytes: int = 2 * 1024 * 1024) -> bytes:
    """Build a realistic 2 MiB corpus from Valk source code + docs."""
    chunks = []
    paths = sorted(glob.glob(os.path.join(ROOT, "src", "**", "*.valk"), recursive=True))
    paths += sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
    for p in paths:
        if p.endswith("dictionary.valk"):
            continue
        with open(p, "rb") as f:
            chunks.append(f.read())
    base = b"\n".join(chunks)
    out = bytearray()
    i = 0
    while len(out) < target_bytes:
        out.extend(base)
        out.extend(f"\n// chunk {i}\n".encode())
        i += 1
    return bytes(out[:target_bytes])


def bench_buf(raw_len: int, iters: int, enc, dec, verify):
    clen = enc()
    dlen = dec(clen)
    assert dlen == raw_len and verify(dlen)

    t0 = time.perf_counter_ns()
    for _ in range(iters):
        clen = enc()
    t1 = time.perf_counter_ns()

    t2 = time.perf_counter_ns()
    for _ in range(iters):
        dlen = dec(clen)
    t3 = time.perf_counter_ns()
    assert dlen == raw_len

    mb = (raw_len * iters) / (1024 * 1024)
    return clen, (clen * 100.0) / raw_len, mb / ((t1 - t0) / 1e9), mb / ((t3 - t2) / 1e9)


def run_c_libs(data: bytes):
    res = {}
    n = len(data)
    src = ctypes.create_string_buffer(data, n)

    # 1. liblz4 (raw block, pre-allocated buffers)
    liblz4 = ctypes.CDLL("liblz4.so.1")
    liblz4.LZ4_compressBound.argtypes = [ctypes.c_int]
    liblz4.LZ4_compressBound.restype = ctypes.c_int
    liblz4.LZ4_compress_default.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    liblz4.LZ4_compress_default.restype = ctypes.c_int
    liblz4.LZ4_decompress_safe.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    liblz4.LZ4_decompress_safe.restype = ctypes.c_int

    bound = liblz4.LZ4_compressBound(n)
    cbuf = ctypes.create_string_buffer(bound)
    dbuf = ctypes.create_string_buffer(n)

    def lz4_enc():
        sz = liblz4.LZ4_compress_default(src, cbuf, n, bound)
        assert sz > 0
        return sz

    def lz4_dec(clen):
        sz = liblz4.LZ4_decompress_safe(cbuf, dbuf, clen, n)
        assert sz == n
        return sz

    res["lz4"] = ("liblz4 (C)", *bench_buf(n, 20, lz4_enc, lz4_dec, lambda dl: dbuf.raw[:dl] == data))

    # 2. libsnappy (raw block, pre-allocated buffers)
    libsnappy = ctypes.CDLL("libsnappy.so.1")
    libsnappy.snappy_max_compressed_length.argtypes = [ctypes.c_size_t]
    libsnappy.snappy_max_compressed_length.restype = ctypes.c_size_t
    libsnappy.snappy_compress.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t)]
    libsnappy.snappy_compress.restype = ctypes.c_int
    libsnappy.snappy_uncompress.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t)]
    libsnappy.snappy_uncompress.restype = ctypes.c_int

    sbound = libsnappy.snappy_max_compressed_length(n)
    scbuf = ctypes.create_string_buffer(sbound)
    sdbuf = ctypes.create_string_buffer(n)
    out_len = ctypes.c_size_t()

    def sn_enc():
        out_len.value = sbound
        rc = libsnappy.snappy_compress(src, n, scbuf, ctypes.byref(out_len))
        assert rc == 0
        return out_len.value

    def sn_dec(clen):
        out_len.value = n
        rc = libsnappy.snappy_uncompress(scbuf, clen, sdbuf, ctypes.byref(out_len))
        assert rc == 0
        return out_len.value

    res["snappy"] = ("libsnappy (C++)", *bench_buf(n, 20, sn_enc, sn_dec, lambda dl: sdbuf.raw[:dl] == data))

    # 3. liblzo2 (lzo1x_1_compress / lzo1x_decompress_safe, pre-allocated buffers)
    liblzo = ctypes.CDLL("liblzo2.so.2")
    liblzo.lzo1x_1_compress.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p]
    liblzo.lzo1x_decompress_safe.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p]

    lzo_bound = n + n // 16 + 64 + 3
    lcbuf = ctypes.create_string_buffer(lzo_bound)
    ldbuf = ctypes.create_string_buffer(n)
    lwrk = ctypes.create_string_buffer(16384 * 8)

    def lzo_enc():
        out_len.value = lzo_bound
        rc = liblzo.lzo1x_1_compress(src, n, lcbuf, ctypes.byref(out_len), lwrk)
        assert rc == 0
        return out_len.value

    def lzo_dec(clen):
        out_len.value = n
        rc = liblzo.lzo1x_decompress_safe(lcbuf, clen, ldbuf, ctypes.byref(out_len), None)
        assert rc == 0
        return out_len.value

    res["lzo"] = ("liblzo2 (C)", *bench_buf(n, 20, lzo_enc, lzo_dec, lambda dl: ldbuf.raw[:dl] == data))

    # 4. libbrotli (q=4, pre-allocated buffers)
    libbrenc = ctypes.CDLL("libbrotlienc.so.1")
    libbrdec = ctypes.CDLL("libbrotlidec.so.1")
    libbrenc.BrotliEncoderMaxCompressedSize.argtypes = [ctypes.c_size_t]
    libbrenc.BrotliEncoderMaxCompressedSize.restype = ctypes.c_size_t
    libbrenc.BrotliEncoderCompress.argtypes = [
        ctypes.c_int, ctypes.c_int, ctypes.c_int,
        ctypes.c_size_t, ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p,
    ]
    libbrenc.BrotliEncoderCompress.restype = ctypes.c_int
    libbrdec.BrotliDecoderDecompress.argtypes = [
        ctypes.c_size_t, ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p,
    ]
    libbrdec.BrotliDecoderDecompress.restype = ctypes.c_int

    br_bound = libbrenc.BrotliEncoderMaxCompressedSize(n)
    brcbuf = ctypes.create_string_buffer(br_bound)
    brdbuf = ctypes.create_string_buffer(n)

    def br_enc():
        out_len.value = br_bound
        ok = libbrenc.BrotliEncoderCompress(4, 22, 0, n, src, ctypes.byref(out_len), brcbuf)
        assert ok == 1
        return out_len.value

    def br_dec(clen):
        out_len.value = n
        rc = libbrdec.BrotliDecoderDecompress(clen, brcbuf, ctypes.byref(out_len), brdbuf)
        assert rc == 1
        return out_len.value

    res["brotli"] = ("libbrotli (C, q=4)", *bench_buf(n, 5, br_enc, br_dec, lambda dl: brdbuf.raw[:dl] == data))

    # 5. libbz2 (level 9, pre-allocated buffers)
    libbz2 = ctypes.CDLL("libbz2.so.1.0")
    libbz2.BZ2_bzBuffToBuffCompress.argtypes = [
        ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint),
        ctypes.c_void_p, ctypes.c_uint,
        ctypes.c_int, ctypes.c_int, ctypes.c_int,
    ]
    libbz2.BZ2_bzBuffToBuffCompress.restype = ctypes.c_int
    libbz2.BZ2_bzBuffToBuffDecompress.argtypes = [
        ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint),
        ctypes.c_void_p, ctypes.c_uint,
        ctypes.c_int, ctypes.c_int,
    ]
    libbz2.BZ2_bzBuffToBuffDecompress.restype = ctypes.c_int

    bz_bound = n + n // 100 + 600
    bzcbuf = ctypes.create_string_buffer(bz_bound)
    bzdbuf = ctypes.create_string_buffer(n)
    bz_len = ctypes.c_uint()

    def bz_enc():
        bz_len.value = bz_bound
        rc = libbz2.BZ2_bzBuffToBuffCompress(bzcbuf, ctypes.byref(bz_len), src, n, 9, 0, 0)
        assert rc == 0
        return bz_len.value

    def bz_dec(clen):
        bz_len.value = n
        rc = libbz2.BZ2_bzBuffToBuffDecompress(bzdbuf, ctypes.byref(bz_len), bzcbuf, clen, 0, 0)
        assert rc == 0
        return bz_len.value

    res["bzip2"] = ("libbz2 (C, -9)", *bench_buf(n, 3, bz_enc, bz_dec, lambda dl: bzdbuf.raw[:dl] == data))

    # 6. liblzma (XZ preset 3, pre-allocated buffers)
    liblzma = ctypes.CDLL("liblzma.so.5")
    liblzma.lzma_stream_buffer_bound.argtypes = [ctypes.c_size_t]
    liblzma.lzma_stream_buffer_bound.restype = ctypes.c_size_t
    liblzma.lzma_easy_buffer_encode.argtypes = [
        ctypes.c_uint32, ctypes.c_int, ctypes.c_void_p,
        ctypes.c_void_p, ctypes.c_size_t,
        ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_size_t,
    ]
    liblzma.lzma_easy_buffer_encode.restype = ctypes.c_int
    liblzma.lzma_stream_buffer_decode.argtypes = [
        ctypes.POINTER(ctypes.c_uint64), ctypes.c_uint32, ctypes.c_void_p,
        ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_size_t,
        ctypes.c_void_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_size_t,
    ]
    liblzma.lzma_stream_buffer_decode.restype = ctypes.c_int

    xz_bound = liblzma.lzma_stream_buffer_bound(n)
    xzcbuf = ctypes.create_string_buffer(xz_bound)
    xzdbuf = ctypes.create_string_buffer(n)
    in_pos = ctypes.c_size_t()
    out_pos = ctypes.c_size_t()
    memlimit = ctypes.c_uint64(1 << 63)

    def xz_enc():
        out_pos.value = 0
        # LZMA_CHECK_CRC64 = 4
        rc = liblzma.lzma_easy_buffer_encode(3, 4, None, src, n, xzcbuf, ctypes.byref(out_pos), xz_bound)
        assert rc == 0
        return out_pos.value

    def xz_dec(clen):
        in_pos.value = 0
        out_pos.value = 0
        memlimit.value = 1 << 63
        rc = liblzma.lzma_stream_buffer_decode(
            ctypes.byref(memlimit), 0, None,
            xzcbuf, ctypes.byref(in_pos), clen,
            xzdbuf, ctypes.byref(out_pos), n,
        )
        assert rc == 0
        return out_pos.value

    res["xz"] = ("liblzma/xz (C, -3)", *bench_buf(n, 2, xz_enc, xz_dec, lambda dl: xzdbuf.raw[:dl] == data))

    # 7. liblzma (LZMA1 .lzma alone preset 3 via Python lzma C module)
    c0 = lzma.compress(data, format=lzma.FORMAT_ALONE, preset=3)
    d0 = lzma.decompress(c0, format=lzma.FORMAT_ALONE)
    assert d0 == data
    iters = 2
    t0 = time.perf_counter_ns()
    for _ in range(iters):
        c = lzma.compress(data, format=lzma.FORMAT_ALONE, preset=3)
    t1 = time.perf_counter_ns()
    t2 = time.perf_counter_ns()
    for _ in range(iters):
        d = lzma.decompress(c, format=lzma.FORMAT_ALONE)
    t3 = time.perf_counter_ns()
    assert len(d) == n
    mb = (n * iters) / (1024 * 1024)
    res["lzma"] = ("liblzma (C, -3)", len(c), (len(c) * 100.0) / n, mb / ((t1 - t0) / 1e9), mb / ((t3 - t2) / 1e9))

    return res


def run_go_bench(corpus_path: str):
    go_code = '''package main

import (
	"bytes"
	"compress/lzw"
	"fmt"
	"io"
	"os"
	"time"
)

func main() {
	data, err := os.ReadFile(os.Args[1])
	if err != nil { panic(err) }

	// LZW (MSB, 8-bit -> Go stdlib compress/lzw) with reusable buffers
	var cbuf bytes.Buffer
	var dbuf bytes.Buffer
	cbuf.Grow(len(data))
	dbuf.Grow(len(data))

	// Warmup
	w0 := lzw.NewWriter(&cbuf, lzw.MSB, 8)
	_, _ = w0.Write(data)
	_ = w0.Close()
	r0 := lzw.NewReader(bytes.NewReader(cbuf.Bytes()), lzw.MSB, 8)
	_, _ = io.Copy(&dbuf, r0)
	_ = r0.Close()
	if dbuf.Len() != len(data) { panic("mismatch") }

	iters := 5
	t0 := time.Now()
	for i := 0; i < iters; i++ {
		cbuf.Reset()
		w := lzw.NewWriter(&cbuf, lzw.MSB, 8)
		_, _ = w.Write(data)
		_ = w.Close()
	}
	t1 := time.Now()
	comp := append([]byte(nil), cbuf.Bytes()...)

	t2 := time.Now()
	for i := 0; i < iters; i++ {
		dbuf.Reset()
		r := lzw.NewReader(bytes.NewReader(comp), lzw.MSB, 8)
		_, _ = io.Copy(&dbuf, r)
		_ = r.Close()
		if dbuf.Len() != len(data) { panic("mismatch") }
	}
	t3 := time.Now()
	mb := float64(len(data)*iters) / (1024.0 * 1024.0)
	fmt.Printf("lzw|%d|%.2f|%.2f|%.2f\\n", len(comp), float64(len(comp))*100.0/float64(len(data)), mb/t1.Sub(t0).Seconds(), mb/t3.Sub(t2).Seconds())
}
'''
    with tempfile.TemporaryDirectory() as td:
        go_file = os.path.join(td, "main.go")
        with open(go_file, "w") as f:
            f.write(go_code)
        out = subprocess.check_output(["go", "run", go_file, corpus_path], text=True)
        res = {}
        for line in out.strip().splitlines():
            k, clen, ratio, enc_mbs, dec_mbs = line.split("|")
            res[k] = (int(clen), float(ratio), float(enc_mbs), float(dec_mbs))
        return res


def main():
    data = build_corpus(2 * 1024 * 1024)
    print(f"Corpus: {len(data):,} bytes ({len(data)/(1024*1024):.1f} MiB of Valk source + docs)\n")

    with tempfile.TemporaryDirectory() as td:
        corpus_path = os.path.join(td, "corpus.bin")
        valk_bin = os.path.join(td, "compresso-bench")
        with open(corpus_path, "wb") as f:
            f.write(data)

        print("Building compresso benchmark (--release)...")
        subprocess.check_call(
            ["valk", "build", os.path.join(ROOT, "bench"), "--release", "-o", valk_bin],
            stdout=subprocess.DEVNULL,
        )

        print("Running compresso (--release, pre-allocated buffers)...")
        valk_out = subprocess.check_output([valk_bin, corpus_path], text=True)
        valk_res = {}
        for line in valk_out.strip().splitlines():
            name, clen, ratio, enc_mbs, dec_mbs = line.split("|")
            valk_res[name] = (int(clen), float(ratio), float(enc_mbs), float(dec_mbs))

        print("Running native C/C++ reference libraries (pre-allocated buffers)...")
        c_res = run_c_libs(data)

        print("Running Go stdlib reference (pre-allocated buffers)...")
        go_res = run_go_bench(corpus_path)

    print("\n" + "=" * 102)
    print(f"{'Algorithm':<12} | {'compresso (pure Valk)':<36} | {'Reference (C/C++/Go)':<47}")
    print(f"{'':<12} | {'Ratio':>6} {'Enc MB/s':>13} {'Dec MB/s':>13} | {'Impl':<20} {'Ratio':>6} {'Enc MB/s':>9} {'Dec MB/s':>9}")
    print("-" * 102)

    order = [
        "lz4",
        "snappy",
        "lzo",
        "lzw",
        "deflate64",
        "brotli",
        "bzip2",
        "lzma",
        "xz",
    ]
    for k in order:
        clen, vr, ve, vd = valk_res[k]
        ref_str = "—"
        if k in c_res:
            impl, _, cr, ce, cd = c_res[k]
            ref_str = f"{impl:<20} {cr:5.1f}% {ce:9.1f} {cd:9.1f}"
        elif k in go_res:
            _, gr, ge, gd = go_res[k]
            ref_str = f"{'Go compress/lzw':<20} {gr:5.1f}% {ge:9.1f} {gd:9.1f}"
        print(f"{k:<12} | {vr:5.1f}% {ve:13.1f} {vd:13.1f} | {ref_str}")
    print("=" * 102)


if __name__ == "__main__":
    main()
