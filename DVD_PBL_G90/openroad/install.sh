#!/bin/bash
# Run inside WSL Ubuntu 22.04 as root. Installs OpenROAD, Yosys (OSS CAD Suite) and OpenROAD-flow-scripts under /opt/eda.
set -e
export DEBIAN_FRONTEND=noninteractive
mkdir -p /opt/eda && cd /opt/eda
apt-get update -qq
apt-get install -y -qq git make time curl python3 python3-pip klayout >/dev/null
echo "== apt tools done"
[ -f openroad.deb ] || curl -sSL -o openroad.deb https://github.com/Precision-Innovations/OpenROAD/releases/download/2024-12-14/openroad_2.0-17598-ga008522d8_amd64-ubuntu-22.04.deb
apt-get install -y -qq ./openroad.deb >/dev/null
echo "== openroad done"
if [ ! -x oss-cad-suite/bin/yosys ]; then
  curl -sSL -o oss.tgz https://github.com/YosysHQ/oss-cad-suite-build/releases/download/2026-12-08/oss-cad-suite-linux-x64-20261208.tgz
  tar xzf oss.tgz && rm oss.tgz
fi
echo "== yosys done"
if [ ! -d ORFS ]; then
  git clone -q --filter=blob:none --no-checkout https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts.git ORFS
  cd ORFS
  git sparse-checkout init --cone; git sparse-checkout set flow/scripts flow/util flow/platforms/sky130hd flow/designs/sky130hd/gcd flow/designs/src/gcd flow/platforms/common flow/platforms/sky130hs
  git checkout -q $(git rev-list -1 --before=2024-12-15 origin/master)
  cd ..
fi
echo "== ORFS done: $(git -C ORFS log -1 --format='%h %ad' --date=short)"
which openroad || find / -name openroad -type f -perm -u+x 2>/dev/null | head -3
oss-cad-suite/bin/yosys -V; klayout -v; du -sh /opt/eda
