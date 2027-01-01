#!/bin/sh
# Starts the core. The data folder is the volume /var/lib/siraf-vpn.
# The first start opens the panel and the proxy to the network
# (siraf-vpn-core -setup-server) and prints the logins.
set -eu

data=/var/lib/siraf-vpn
mkdir -p "$data"
if [ ! -f "$data/config.json" ]; then
  siraf-vpn-core -data-dir "$data" -setup-server=-
fi
exec siraf-vpn-core -plain -data-dir "$data"
