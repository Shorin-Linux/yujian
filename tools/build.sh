#!/bin/sh
# 编译占用最低的静态程序，在你自己的项目目录里运行：<yujian 的目录>/tools/build.sh [给 cargo 的参数，例如 --example ask]。
# 产物在 target/x86_64-unknown-linux-musl/release/。要有 nightly 的 rust-src、gcc、binutils、python3。只支持 x86-64 的 Linux。
# 它重新编译标准库，再用 link.sh 把少用的代码单独分段：平常只载入用得到的部分。你的 Cargo.toml 里请照这个仓库的写 [profile.release]。
set -e
here=$(cd "$(dirname "$0")" && pwd)
export TARGET=x86_64-unknown-linux-musl
export RUSTFLAGS="-Zrelax-elf-relocations=yes -Zlocation-detail=none -Zfmt-debug=none -Cforce-unwind-tables=no -Cpanic=immediate-abort -Zunstable-options -Clinker-flavor=gcc -Clinker=$here/link.sh"
exec "${CARGO:-cargo}" build --release --target "$TARGET" -Zbuild-std=std,panic_abort -Zbuild-std-features=optimize_for_size "$@"
