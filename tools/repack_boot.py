#!/usr/bin/env python3
"""用自编译的 Image.gz 替换 stock boot.img 里的内核，其余部分（header/ramdisk/签名区）
原样保留。适用于 Android boot header v3/v4（GKI）。

用法: python3 repack_boot.py <stock_boot.img> <Image.gz> <输出 boot.img>
"""
import struct
import sys
import os

MAGIC = b"ANDROID!"


def align(n, page):
    return (n + page - 1) // page * page


def parse(path):
    data = open(path, "rb").read()
    if data[:8] != MAGIC:
        sys.exit(f"{path}: 不是 Android boot 镜像")
    kernel_size, ramdisk_size, os_version, header_size = struct.unpack("<4I", data[8:24])
    header_version = struct.unpack("<I", data[40:44])[0]
    if header_version < 3:
        sys.exit(f"header_version={header_version}，只支持 v3/v4")
    page = 4096
    hdr = data[:page]
    off = page
    kernel = data[off:off + kernel_size]
    off += align(kernel_size, page)
    ramdisk = data[off:off + ramdisk_size]
    off += align(ramdisk_size, page)
    tail = data[off:]  # boot signature (v4, 4096B) + padding
    return dict(page=page, hdr=hdr, kernel=kernel, ramdisk=ramdisk, tail=tail,
                kernel_size=kernel_size, ramdisk_size=ramdisk_size,
                os_version=os_version, header_size=header_size,
                header_version=header_version)


def build(info, new_kernel, out_path):
    page = info["page"]
    hdr = bytearray(info["hdr"])
    if len(new_kernel) > len(info["kernel"]) and info["kernel_size"] != len(info["kernel"]):
        pass
    struct.pack_into("<I", hdr, 8, len(new_kernel))

    tail = info["tail"]
    # v4 尾部的 4096 字节 AVB 签名在内核变动后必然失效；这里清零，
    # 配合解锁 BL + fastboot --disable-verity --disable-verification 使用。
    if info["header_version"] >= 4 and len(tail) >= 4096:
        tail = b"\x00" * 4096 + tail[4096:]

    body = bytearray()
    body += bytes(hdr)
    body += new_kernel + b"\x00" * (align(len(new_kernel), page) - len(new_kernel))
    body += info["ramdisk"] + b"\x00" * (align(len(info["ramdisk"]), page) - len(info["ramdisk"]))
    body += tail
    body += b"\x00" * (align(len(body), page) - len(body))
    open(out_path, "wb").write(bytes(body))
    return len(body)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    stock, kernel_path, out = sys.argv[1:4]
    info = parse(stock)
    new_kernel = open(kernel_path, "rb").read()
    print(f"stock : kernel={info['kernel_size']} ramdisk={info['ramdisk_size']} "
          f"header=v{info['header_version']} os=0x{info['os_version']:08x}")
    print(f"new   : {kernel_path} {len(new_kernel)} bytes")
    size = build(info, new_kernel, out)
    chk = parse(out)
    print(f"out   : {out} {size} bytes, kernel={chk['kernel_size']}, "
          f"ramdisk={chk['ramdisk_size']} (不变), header=v{chk['header_version']}")
    if chk["ramdisk"] != info["ramdisk"]:
        sys.exit("ramdisk 校验失败")


if __name__ == "__main__":
    main()
