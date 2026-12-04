#!/usr/bin/env python3
"""List/scan class definitions (not references) in one or more dex files.

Usage: py tools/dex_class_check.py <file.dex> [more.dex ...] [--prefix p] [--list]
"""
import struct
import sys


def read_classes(path):
    with open(path, 'rb') as f:
        data = f.read()
    if data[:4] != b'dex\n':
        raise ValueError(f'{path}: not a dex file')
    string_ids_size, string_ids_off = struct.unpack_from('<II', data, 0x38)
    type_ids_size, type_ids_off = struct.unpack_from('<II', data, 0x40)
    class_defs_size, class_defs_off = struct.unpack_from('<II', data, 0x60)

    def uleb(p):
        n = 0
        shift = 0
        while True:
            b = data[p]
            p += 1
            n |= (b & 0x7F) << shift
            if not b & 0x80:
                return n, p
            shift += 7

    def string(i):
        off = struct.unpack_from('<I', data, string_ids_off + 4 * i)[0]
        _, p = uleb(off)  # utf16 length
        # read mutf8 until NUL
        end = data.index(b'\x00', p)
        return data[p:end].decode('utf-8', 'replace')

    classes = []
    for i in range(class_defs_size):
        class_idx = struct.unpack_from('<I', data, class_defs_off + 32 * i)[0]
        desc_idx = struct.unpack_from('<I', data, type_ids_off + 4 * class_idx)[0]
        classes.append(string(desc_idx))
    return classes


def main():
    args = [a for a in sys.argv[1:]]
    list_mode = '--list' in args
    args = [a for a in args if a != '--list']
    prefixes = []
    while '--prefix' in args:
        i = args.index('--prefix')
        prefixes.append(args[i + 1])
        del args[i:i + 2]
    files = args
    all_classes = {}
    for f in files:
        for c in read_classes(f):
            all_classes[c] = f
    print(f'total class definitions: {len(all_classes)}')
    for p in prefixes:
        hits = sorted(c for c in all_classes if c.startswith(p))
        print(f'{p}: {len(hits)} defined')
        if list_mode:
            for c in hits:
                print('   ', c)


if __name__ == '__main__':
    main()
