#!/usr/bin/env python3
"""Brand the desktop bundle while preserving its established executable layout."""
from pathlib import Path
import re

path = Path("pcsx2/Resources/Info.plist.in")
text = path.read_text()
for key, value in (
    ("CFBundleName", "ARMSX2 Extended"),
    ("CFBundleDisplayName", "ARMSX2 Extended"),
    ("CFBundleIdentifier", "org.ncaanext.armsx2-extended-mac"),
):
    pattern = rf"(<key>{key}</key>\s*<string>)[^<]+(</string>)"
    text, count = re.subn(pattern, rf"\g<1>{value}\g<2>", text, count=1)
    if count != 1:
        raise SystemExit(f"Missing macOS bundle key: {key}")
path.write_text(text)
print("Applied ARMSX2 Extended macOS bundle identity")
