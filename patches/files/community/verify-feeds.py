#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Match installed feed revisions and edits to the reviewed patch inputs."""
from pathlib import Path
import os
import re
import subprocess
import tempfile
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FEEDS = {
    "luci": ("modules/luci-base/htdocs/luci-static/resources/network.js",
             "modules/luci-base/po/ja/base.po",
             "modules/luci-base/root/usr/share/rpcd/acl.d/luci-base.json",
             "modules/luci-base/root/usr/share/rpcd/ucode/luci",
             "modules/luci-mod-dashboard/htdocs/luci-static/resources/view/dashboard/include/30_wifi.js",
             "modules/luci-mod-network/htdocs/luci-static/resources/view/network/wireless.js",
             "modules/luci-mod-status/htdocs/luci-static/resources/view/status/include/60_wifi.js",
             "modules/luci-mod-system/htdocs/luci-static/resources/view/system/flash.js"),
    "packages": ("net/prplmesh/Makefile", "net/adblock/Makefile", "net/adblock/files/adblock.conf",
                 "net/adblock/files/adblock.feeds"),
}


def need(ok, message):
    if not ok:
        raise SystemExit(message)


def verify(feed, pin, work):
    path = ROOT / "feeds" / feed

    def git(*args):
        return subprocess.check_output(["git", "-C", path, *args],
                                       env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"))

    need(not path.is_symlink() and (path / ".git").is_dir(), f"Missing {feed} checkout")
    need(git("rev-parse", "HEAD").decode().strip() == pin, f"Wrong {feed} revision")
    for original in FEEDS[feed]:
        source = work / original
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(git("show", f"{pin}:{original}"))
        subprocess.run(["git", "apply", "--no-index", "-p2", "--include=" + original,
                        "--whitespace=nowarn", HERE / "feeds.patch"],
                       cwd=work, check=True)
    if feed == "packages":
        sync = work / "net/prplmesh/patches/100-stock-platform.patch"
        sync.parent.mkdir(parents=True)
        sync.write_bytes((HERE / "prplmesh.patch").read_bytes())
    expected = {p.relative_to(work).as_posix() for p in work.rglob("*") if p.is_file()}
    changed = git("diff", "--name-only", "--no-renames", "-z", pin, "--")
    extra = git("ls-files", "--others", "-z")
    found = {os.fsdecode(item) for item in (changed + extra).split(b"\0") if item}
    # The pinned LuCI host tools also build in the feed during make.
    if feed == "luci":
        generated = "contrib/lemon jsmin jsmin.o lib/lmo.o lib/plural_formula.c " \
                    "lib/plural_formula.h lib/plural_formula.o po2lmo po2lmo.o"
        for name in generated.split():
            rel = "modules/luci-base/src/" + name
            if rel in found:
                need((path / rel).is_file() and not (path / rel).is_symlink(),
                     "Unexpected LuCI build output")
                found.remove(rel)
    need(found == expected, f"Unexpected change set in {feed}")
    for rel in expected:
        current = path / rel
        need(current.is_file() and not current.is_symlink()
             and not current.stat().st_mode & 0o111
             and current.read_bytes() == (work / rel).read_bytes(),
             f"Unexpected {feed} input {rel}")
    print(f"Verified {feed} at {pin[:12]} with {len(expected)} reviewed changes.")


def main():
    pins = HERE / "feeds.conf"
    live = ROOT / "feeds.conf"
    need(sys.argv[1:] in ([], ["--development"]), "Unexpected verification profile")
    need(live.is_file() and not live.is_symlink() and live.read_bytes() == pins.read_bytes(),
         "Live feeds differ from the Community pins")
    entries = subprocess.check_output(["git", "apply", "--numstat", HERE / "feeds.patch"],
                                      cwd=ROOT, text=True)
    paths = [line.split("\t")[-1] for line in entries.splitlines()]
    need(sorted(paths) == sorted(f"{k}/{v}" for k, files in FEEDS.items() for v in files),
         "Unexpected or repeated feed patch target")
    checked = set()
    for line in pins.read_text().splitlines():
        kind, feed, url = line.split()
        _, _, pin = url.rpartition("^")
        need(kind == "src-git" and feed in FEEDS and feed not in checked
             and re.fullmatch("[0-9a-f]{40}", pin), "Unexpected Community feed pin")
        with tempfile.TemporaryDirectory(prefix="ln6001-feed-") as folder:
            verify(feed, pin, Path(folder))
        checked.add(feed)
    need(checked == set(FEEDS), "Missing Community feed")


if __name__ == "__main__":
    main()
