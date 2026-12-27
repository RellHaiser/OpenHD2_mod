#!/bin/sh
# sh tools/fastnoise/build.sh [fastnoise] [raster]     (none = both; close every program that uses them first)
cd "$(dirname "$0")" && for n in ${@:-fastnoise raster}; do
"/c/Program Files/LLVM/bin/clang" -O2 -msse4.1 -ffp-contract=off -fno-fast-math -fno-builtin -shared -nostdlib -fuse-ld=lld -Wl,/entry:DllMainCRTStartup -o $n.dll $n.c && rm -f $n.lib $n.exp; done
