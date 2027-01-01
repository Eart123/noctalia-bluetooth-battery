#!/usr/bin/env python3
"""Read battery levels for connected BlueZ devices and draw their bar icons."""
import json
import math
import pathlib
import re
import subprocess
import sys

# SVG paths in a 24-unit coordinate system.
ICONS = {
    "mouse": '<rect x="6" y="2" width="12" height="20" rx="6"/><path d="M12 2v7M6 10h12"/>',
    "keyboard": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M5 9h2m3 0h2m3 0h3M5 12h2m3 0h2m3 0h3M8 16h8"/>',
    "headphones": '<path d="M3 14v-3a9 9 0 0 1 18 0v3"/><rect x="3" y="12" width="4" height="8" rx="2"/><rect x="17" y="12" width="4" height="8" rx="2"/>',
    "headset": '<path d="M3 14v-3a9 9 0 0 1 18 0v3M20 17v3h-7"/><rect x="3" y="12" width="4" height="7" rx="2"/><rect x="17" y="12" width="4" height="7" rx="2"/>',
    "phone": '<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M10 5h4m-3 14h2"/>',
    "computer": '<rect x="3" y="3" width="18" height="13" rx="2"/><path d="M8 21h8m-4-5v5"/>',
    "gamepad": '<path d="M7 7h10c3 0 4 3 5 9 1 4-2 5-4 2l-3-3H9l-3 3c-2 3-5 2-4-2 1-6 2-9 5-9zM6 11h5m-2.5-2.5v5m7-2h.1m3 2h.1"/>',
    "speaker": '<rect x="5" y="2" width="14" height="20" rx="2"/><circle cx="12" cy="15" r="4"/><circle cx="12" cy="6" r="1"/>',
    "watch": '<rect x="6" y="6" width="12" height="12" rx="3"/><path d="M9 6V2h6v4m-6 12v4h6v-4m-3-9v3l2 1"/>',
    "bluetooth": '<path d="M7 7l10 10-5 4V3l5 4L7 17"/>',
}

def device_kind(icon, name):
    value = (icon or "").lower()
    for needle, kind in [("mouse","mouse"), ("keyboard","keyboard"),
                         ("headset","headset"), ("headphones","headphones"),
                         ("headphone","headphones"), ("phone","phone"),
                         ("gaming","gamepad"), ("gamepad","gamepad"),
                         ("speaker","speaker"), ("computer","computer"),
                         ("watch","watch")]:
        if needle in value:
            return kind
    for needle, kind in [("mouse","mouse"), ("keyboard","keyboard"), ("headset","headset"), ("headphone","headphones"), ("earbuds","headphones"), ("gamepad","gamepad")]:
        if needle in (name or "").lower():
            return kind
    return "bluetooth"

def draw_icon(kind, level, directory):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{kind}-{level}.svg"
    if target.exists():
        return str(target)
    color = "#f08080" if level <= 20 else "#65c9c0"
    circumference = 2 * math.pi * 13
    length = circumference * level / 100
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">
<defs><clipPath id="inside"><circle cx="16" cy="16" r="10.5"/></clipPath></defs>
<rect x="5" y="{26.5 - 21 * level / 100:.3f}" width="22" height="{21 * level / 100:.3f}" fill="{color}" opacity=".23" clip-path="url(#inside)"/>
<circle cx="16" cy="16" r="13" fill="none" stroke="#87939c" stroke-opacity=".35" stroke-width="2.2"/>
<circle cx="16" cy="16" r="13" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="{length:.3f} {circumference:.3f}" transform="rotate(-90 16 16)" opacity="{0 if level == 0 else 1}"/>
<g transform="translate(8 8) scale(.666667)" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[kind]}</g></svg>'''
    target.write_text(svg, encoding="utf-8")
    return str(target)

def run(*args):
    return subprocess.run(["/usr/bin/bluetoothctl", *args], capture_output=True,
                          text=True, timeout=5, check=True).stdout

def parse_info(text, fallback):
    name = re.search(r"^\s*(?:Alias|Name):\s*(.+)$", text, re.M)
    icon = re.search(r"^\s*Icon:\s*(.+)$", text, re.M)
    battery = re.search(r"Battery Percentage:\s*(?:0x[0-9a-fA-F]+\s*\((\d+)\)|(\d+))", text)
    if not battery:
        return None
    level = int(battery.group(1) or battery.group(2))
    if not 0 <= level <= 100:
        return None
    label = name.group(1).strip() if name else fallback
    return {"name": label, "battery": level,
            "kind": device_kind(icon.group(1) if icon else "", label)}

def main(asset_dir=None):
    try:
        lines = run("devices", "Connected").splitlines()
        devices = []
        for line in lines:
            m = re.match(r"Device ([0-9A-Fa-f:]{17}) (.+)", line)
            if not m:
                continue
            try:
                entry = parse_info(run("info", m.group(1)), m.group(2))
                if entry:
                    if asset_dir:
                        entry["image"] = draw_icon(entry["kind"], entry["battery"], pathlib.Path(asset_dir))
                    devices.append(entry)
            except (subprocess.SubprocessError, OSError):
                continue
        devices.sort(key=lambda x: (x["battery"], x["name"]))
        return {"devices": devices, "error": None}
    except (subprocess.SubprocessError, OSError):
        return {"devices": [], "error": "Bluetooth bilgisi alınamadı"}

if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else None), ensure_ascii=False))
