#!/usr/bin/env python3
import bz2
import ctypes
import glob
import lzma
import os
import subprocess
import tempfile
import time
import brotli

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


def bench_fn(data: bytes, iters: int, enc, dec):
    c0 = enc(data)
    d0 = dec(c0)
    assert d0 == data
    t0 = time.perf_counter_ns()
    for _ in range(iters):
        c = enc(data)
    t1 = time.perf_counter_ns()
    t2 = time.perf_counter_ns()
    for _ in range(iters):
        d = dec(c)
    t3 = time.perf_counter_ns()
    assert len(d) == len(data)
    mb = (len(data) * iters) / (1024 * 1024)
    return len(c), (len(c) * 100.0) / len(data), mb / ((t1 - t0) / 1e9), mb / ((t3 - t2) / 1e9)


def run_c_libs(data: bytes):
    res = {}
    n = len(data)

    # liblz4 (raw block)
    liblz4 = ctypes.CDLL("liblz4.so.1")
    liblz4.LZ4_compressBound.argtypes = [ctypes.c_int]
    liblz4.LZ4_compressBound.restype = ctypes.c_int
    liblz4.LZ4_compress_default.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_int]
    liblz4.LZ4_compress_default.restype = ctypes.c_int
    liblz4.LZ4_decompress_safe.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_int]
    liblz4.LZ4_decompress_safe.restype = ctypes.c_int

    bound = liblz4.LZ4_compressBound(n)
    cbuf = ctypes.create_string_buffer(bound)
    dbuf = ctypes.create_string_buffer(n)

    def lz4_enc(b):
        sz = liblz4.LZ4_compress_default(b, cbuf, len(b), bound)
        assert sz > 0
        return cbuf.raw[:sz]

    def lz4_dec(c):
        sz = liblz4.LZ4_decompress_safe(c, dbuf, len(c), n)
        assert sz == n
        return dbuf.raw[:sz]

    res["lz4_block"] = ("liblz4 (C)", *bench_fn(data, 20, lz4_enc, lz4_dec))

    # libsnappy (raw block)
    libsnappy = ctypes.CDLL("libsnappy.so.1")
    libsnappy.snappy_max_compressed_length.argtypes = [ctypes.c_size_t]
    libsnappy.snappy_max_compressed_length.restype = ctypes.c_size_t
    libsnappy.snappy_compress.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.POINTER(ctypes.c_size_t)]
    libsnappy.snappy_compress.restype = ctypes.c_int
    libsnappy.snappy_uncompress.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.POINTER(ctypes.c_size_t)]
    libsnappy.snappy_uncompress.restype = ctypes.c_int

    sbound = libsnappy.snappy_max_compressed_length(n)
    scbuf = ctypes.create_string_buffer(sbound)
    sdbuf = ctypes.create_string_buffer(n)

    def sn_enc(b):
        out_len = ctypes.c_size_t(sbound)
        rc = libsnappy.snappy_compress(b, len(b), scbuf, ctypes.byref(out_len))
        assert rc == 0
        return scbuf.raw[: out_len.value]

    def sn_dec(c):
        out_len = ctypes.c_size_t(n)
        rc = libsnappy.snappy_uncompress(c, len(c), sdbuf, ctypes.byref(out_len))
        assert rc == 0 and out_len.value == n
        return sdbuf.raw[: out_len.value]

    res["snappy_block"] = ("libsnappy (C++)", *bench_fn(data, 20, sn_enc, sn_dec))

    # liblzo2 (lzo1x_1_compress / lzo1x_decompress_safe)
    liblzo = ctypes.CDLL("liblzo2.so.2")
    liblzo.__lzo_init_v2.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]
    liblzo.lzo1x_1_compress.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_char_p]
    liblzo.lzo1x_decompress_safe.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p, ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p]

    lzo_bound = n + n // 16 + 64 + 3
    lcbuf = ctypes.create_string_buffer(lzo_bound)
    ldbuf = ctypes.create_string_buffer(n)
    lwrk = ctypes.create_string_buffer(16384 * 8)

    def lzo_enc(b):
        out_len = ctypes.c_size_t(lzo_bound)
        rc = liblzo.lzo1x_1_compress(b, len(b), lcbuf, ctypes.byref(out_len), lwrk)
        assert rc == 0
        return lcbuf.raw[: out_len.value]

    def lzo_dec(c):
        out_len = ctypes.c_size_t(n)
        rc = liblzo.lzo1x_decompress_safe(c, len(c), ldbuf, ctypes.byref(out_len), None)
        assert rc == 0 and out_len.value == n
        return ldbuf.raw[: out_len.value]

    res["lzo1x"] = ("liblzo2 (C)", *bench_fn(data, 20, lzo_enc, lzo_dec))

    # Python C-backed stdlib / brotli
    res["brotli_4"] = (
        "libbrotli (C, q=4)",
        *bench_fn(data, 5, lambda b: brotli.compress(b, quality=4), brotli.decompress),
    )
    res["bzip2_9"] = (
        "libbz2 (C, -9)",
        *bench_fn(data, 3, lambda b: bz2.compress(b, compresslevel=9), bz2.decompress),
    )
    res["lzma_3"] = (
        "liblzma (C, -3)",
        *bench_fn(
            data,
            2,
            lambda b: lzma.compress(b, format=lzma.FORMAT_ALONE, preset=3),
            lambda c: lzma.decompress(c, format=lzma.FORMAT_ALONE),
        ),
    )
    res["xz_3"] = (
        "liblzma/xz (C, -3)",
        *bench_fn(
            data,
            2,
            lambda b: lzma.compress(b, format=lzma.FORMAT_XZ, preset=3),
            lambda c: lzma.decompress(c, format=lzma.FORMAT_XZ),
        ),
    )
    return res


def run_go_bench(corpus_path: str):
    go_code = '''package main

import (
	"bytes"
	"compress/bzip2"
	"compress/lzw"
	"fmt"
	"io"
	"os"
	"time"
)

func main() {
	data, err := os.ReadFile(os.Args[1])
	if err != nil { panic(err) }

	// LZW (MSB, 8-bit -> Go stdlib compress/lzw)
	var cbuf bytes.Buffer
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
		r := lzw.NewReader(bytes.NewReader(comp), lzw.MSB, 8)
		out, _ := io.ReadAll(r)
		_ = r.Close()
		if len(out) != len(data) { panic("mismatch") }
	}
	t3 := time.Now()
	mb := float64(len(data)*iters) / (1024.0 * 1024.0)
	fmt.Printf("lzw_tiff|%d|%.2f|%.2f|%.2f\\n", len(comp), float64(len(comp))*100.0/float64(len(data)), mb/t1.Sub(t0).Seconds(), mb/t3.Sub(t2).Seconds())

	// bzip2 decode only (Go stdlib only has bzip2 decoder)
	bzData, err := os.ReadFile(os.Args[2])
	if err != nil { panic(err) }
	t4 := time.Now()
	biters := 3
	for i := 0; i < biters; i++ {
		out, err := io.ReadAll(bzip2.NewReader(bytes.NewReader(bzData)))
		if err != nil || len(out) != len(data) { panic("bz2 mismatch") }
	}
	t5 := time.Now()
	bmb := float64(len(data)*biters) / (1024.0 * 1024.0)
	fmt.Printf("bzip2_dec|%d|%.2f|0.0|%.2f\\n", len(bzData), float64(len(bzData))*100.0/float64(len(data)), bmb/t5.Sub(t4).Seconds())
}
'''
    with tempfile.TemporaryDirectory() as td:
        go_file = os.path.join(td, "main.go")
        bz_file = os.path.join(td, "corpus.bz2")
        with open(go_file, "w") as f:
            f.write(go_code)
        with open(corpus_path, "rb") as f:
            raw = f.read()
        with open(bz_file, "wb") as f:
            f.write(bz2.compress(raw, compresslevel=9))
        out = subprocess.check_output(["go", "run", go_file, corpus_path, bz_file], text=True)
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

        print("Running compresso (--release)...")
        valk_out = subprocess.check_output([valk_bin, corpus_path], text=True)
        valk_res = {}
        for line in valk_out.strip().splitlines():
            name, clen, ratio, enc_mbs, dec_mbs = line.split("|")
            valk_res[name] = (int(clen), float(ratio), float(enc_mbs), float(dec_mbs))

        print("Running native C/C++ reference libraries...")
        c_res = run_c_libs(data)

        print("Running Go stdlib reference...")
        go_res = run_go_bench(corpus_path)

    print("\n" + "=" * 102)
    print(f"{'Algorithm':<15} | {'compresso (pure Valk)':<36} | {'Reference (C/C++/Go)':<44}")
    print(f"{'':<15} | {'Ratio':>6} {'Enc MB/s':>13} {'Dec MB/s':>13} | {'Impl':<18} {'Ratio':>6} {'Enc MB/s':>9} {'Dec MB/s':>9}")
    print("-" * 102)

    order = [
        "lz4_block",
        "lz4_block_in",
        "lz4_frame",
        "snappy_block",
        "snappy_framed",
        "lzo1x",
        "lzw_tiff",
        "deflate64_6",
        "brotli_4",
        "bzip2_9",
        "lzma_3",
        "xz_3",
    ]
    for k in order:
        clen, vr, ve, vd = valk_res[k]
        ref_str = "—"
        if k in c_res:
            impl, _, cr, ce, cd = c_res[k]
            ref_str = f"{impl:<18} {cr:5.1f}% {ce:9.1f} {cd:9.1f}"
        elif k == "lz4_block_in" and "lz4_block" in c_res:
            impl, _, cr, ce, cd = c_res["lz4_block"]
            ref_str = f"{impl:<18} {cr:5.1f}% {ce:9.1f} {cd:9.1f}"
        elif k == "lzw_tiff" and "lzw_tiff" in go_res:
            _, gr, ge, gd = go_res["lzw_tiff"]
            ref_str = f"{'Go compress/lzw':<18} {gr:5.1f}% {ge:9.1f} {gd:9.1f}"
        print(f"{k:<15} | {vr:5.1f}% {ve:13.1f} {vd:13.1f} | {ref_str}")

    if "bzip2_dec" in go_res:
        _, gr, _, gd = go_res["bzip2_dec"]
        print(f"{'bzip2_9 (Go)':<15} | {'':>36} | {'Go compress/bzip2':<18} {gr:5.1f}% {'n/a':>9} {gd:9.1f}")
    print("=" * 102)


if __name__ == "__main__":
    main()
