#!/bin/bash
# Gets everything needed to make new people (about 600 MB, 1-2 minutes). Work folder: $PPL (default /home/claude/ppl)
set -e; W=${PPL:-/home/claude/ppl}; HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$W/dl/sys" "$W/dl/ext" "$W/view" "$W/out"; cd "$W/dl"
python3 -c "import bpy" 2>/dev/null || pip install -q --break-system-packages bpy
[ -d mpfb2 ] || git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2.git
U=https://files.makehumancommunity.org/asset_packs
[ -d sys/skins ] || { curl -sfL -o a.zip $U/makehuman_system_assets/makehuman_system_assets_cc0.zip; unzip -q -o a.zip -d sys; }
for p in skins01 skins02 hair01 shirts01 pants01; do [ -d ext/$p ] || { curl -sfL -o $p.zip $U/$p/${p}_cc0.zip; unzip -q -o $p.zip -d ext/$p; }; done
E=$(python3 -c "import bpy;print(bpy.utils.user_resource('EXTENSIONS'))"); mkdir -p "$E/user_default"; [ -d "$E/user_default/mpfb" ] || cp -r mpfb2/src/mpfb "$E/user_default/"
cd "$W"; PPL="$W" python3 "$HERE/cloth.py"; echo READY "$W"
