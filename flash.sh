#!/usr/bin/env bash
# Puts the firmware on a classic ESP32 devkit (ESP-WROOM-32, 4MB). Usage: ./flash.sh [port]
set -euo pipefail
cd "$(dirname "$0")/bin"

port="${1:-}"
if [ -z "$port" ]; then
  shopt -s nullglob
  ports=(/dev/cu.usbserial* /dev/cu.wchusbserial* /dev/cu.SLAB_USBtoUART* /dev/ttyUSB*)
  if [ ${#ports[@]} -eq 0 ]; then
    echo "no board found. try another usb cable (some only charge), or pass the port: ./flash.sh /dev/cu.something"; exit 1
  elif [ ${#ports[@]} -gt 1 ]; then
    echo "more than one port. pick one:  ./flash.sh ${ports[0]}"; printf '  %s\n' "${ports[@]}"; exit 1
  fi
  port="${ports[0]}"
fi

venv="$HOME/.cache/dont-press-button/venv"
if [ ! -x "$venv/bin/python" ] || ! "$venv/bin/python" -c 'import esptool' 2>/dev/null; then
  echo "getting the flashing tool (once)..."
  python3 -m venv "$venv"
  "$venv/bin/pip" install -q 'esptool>=5'
fi

echo "installing a bad idea on $port ..."
"$venv/bin/python" -m esptool --chip esp32 --port "$port" --baud 460800 write-flash \
  0x1000 bootloader.bin 0x8000 partitions.bin 0xe000 boot_app0.bin 0x10000 dont-press-button.bin

echo
echo "done. whatever you do, don't press it."
