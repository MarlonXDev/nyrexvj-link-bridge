#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 MarlonXFurry

import argparse
import hashlib
import json
import os
import re
import sys

PLATFORMS = ["linux-x64", "windows-x64", "macos-universal"]
MIN_ADAPTER_REVISION = 1


def define(header, name):
    match = re.search(r"#define\s+" + name + r"\s+(\d+)u", header)
    if not match:
        sys.exit("missing " + name + " in the protocol header")
    return int(match.group(1))


def main():
    parser = argparse.ArgumentParser(description="Writes bridge-index.json for a release")
    parser.add_argument("--version", required=True)
    parser.add_argument("--folder", required=True)
    parser.add_argument("--header", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+", args.version):
        sys.exit("bad version " + args.version)
    with open(args.header, encoding="utf-8") as handle:
        header = handle.read()
    assets = {}
    for platform in PLATFORMS:
        name = "nyrexvj-link-bridge-%s-%s.zip" % (args.version, platform)
        path = os.path.join(args.folder, name)
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as handle:
            data = handle.read()
        assets[platform] = {"name": name, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    if "linux-x64" not in assets or "windows-x64" not in assets:
        sys.exit("the Linux and the Windows package are needed")
    index = {
        "assets": assets,
        "format": "nyrexvj-link-bridge-index",
        "formatVersion": 1,
        "license": "GPL-2.0-or-later",
        "minAdapterRevision": MIN_ADAPTER_REVISION,
        "protocol": define(header, "NVJ_LINK_IPC_VERSION"),
        "revision": define(header, "NVJ_LINK_IPC_REVISION"),
        "version": args.version,
    }
    text = json.dumps(index, sort_keys=True, separators=(",", ":"))
    with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


if __name__ == "__main__":
    main()
