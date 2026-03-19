#!/usr/bin/env python3
"""
Bypass JetBrains Air IDE region restriction for China Mainland users.

JetBrains Air has a client-side hardcoded check that blocks users whose region
preference is set to "china". This script changes the region preference to
"americas" so that Air can start normally.
"""

import plistlib
import os
import sys

PLIST_PATH = os.path.expanduser("~/Library/Preferences/com.apple.java.util.prefs.plist")
TARGET_REGION = "americas"


def get_current_region(data):
    try:
        return data["/"]["jetbrains/"]["region/"]["code"]
    except (KeyError, TypeError):
        return None


def set_region(data, region):
    root = data.get("/", {})
    jb = root.get("jetbrains/", "")
    if not isinstance(jb, dict):
        jb = {}
    if "region/" not in jb:
        jb["region/"] = {}
    jb["region/"]["code"] = region
    root["jetbrains/"] = jb
    data["/"] = root
    return data


def main():
    if sys.platform != "darwin":
        print("Error: This script only works on macOS.")
        sys.exit(1)

    if not os.path.exists(PLIST_PATH):
        print(f"Error: {PLIST_PATH} not found.")
        print("Make sure Java/JetBrains products have been run at least once.")
        sys.exit(1)

    with open(PLIST_PATH, "rb") as f:
        data = plistlib.load(f)

    current = get_current_region(data)
    print(f"Current region: {current or '(not set)'}")

    if current == TARGET_REGION:
        print(f"Region is already set to '{TARGET_REGION}'. No changes needed.")
        return

    data = set_region(data, TARGET_REGION)

    with open(PLIST_PATH, "wb") as f:
        plistlib.dump(data, f)

    print(f"Region changed to '{TARGET_REGION}'.")
    print("Restart JetBrains Air to take effect.")


if __name__ == "__main__":
    main()
