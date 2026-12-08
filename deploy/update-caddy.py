#!/usr/bin/env python3
"""Swap the codebunny.net blocks in a shared Caddyfile for deploy/Caddyfile.

Only blocks whose addresses are all codebunny.net / www / web / portfolio subdomains are
touched; every other site in the file is left exactly as it is. Re-running is safe: the
managed section between the >>> / <<< markers is replaced.

Usage: python3 deploy/update-caddy.py /opt/crm/Caddyfile
It writes a timestamped backup first, edits the file IN PLACE (same inode, so a Docker
bind mount of the single file sees the change) and prints a diff. It does not reload Caddy.
"""
import datetime
import difflib
import os
import re
import shutil
import sys

TARGETS = {"codebunny.net", "www.codebunny.net", "web.codebunny.net", "portfolio.codebunny.net"}
START = "# >>> codebunny.net (managed by deploy/update-caddy.py) >>>"
END = "# <<< codebunny.net <<<"


def managed_block():
    here = os.path.dirname(os.path.abspath(__file__))
    lines = open(os.path.join(here, "Caddyfile")).read().splitlines()
    body = "\n".join(l for l in lines if not l.startswith("#")).strip()
    return f"{START}\n{body}\n{END}"


def addresses(line):
    head = line.rstrip()[:-1]
    return {a.strip().replace("https://", "").replace("http://", "").rstrip("/") for a in re.split(r"[,\s]+", head) if a.strip()}


def main(path):
    original = open(path).read()
    block = managed_block()
    if START in original and END in original:
        a, b = original.index(START), original.index(END) + len(END)
        updated = original[:a] + block + original[b:]
    else:
        lines = original.splitlines(keepends=True)
        out, i, inserted, removed = [], 0, False, []
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            if not line[:1].isspace() and stripped.endswith("{") and not stripped.startswith("#"):
                depth, j = 0, i
                while j < len(lines):
                    depth += lines[j].count("{") - lines[j].count("}")
                    j += 1
                    if depth <= 0:
                        break
                addrs = addresses(stripped)
                if addrs and addrs <= TARGETS:
                    removed.append(stripped)
                    if not inserted:
                        out.append(block + "\n")
                        inserted = True
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    out.append("\n")
                    i = j
                    continue
                out.extend(lines[i:j])
                i = j
                continue
            out.append(line)
            i += 1
        if not removed:
            sys.exit("No codebunny.net block found; nothing changed. Check the path.")
        updated = "".join(out)
        print("Replaced blocks:", *removed, sep="\n  ")
    if updated == original:
        print("Already up to date; nothing changed.")
        return
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    shutil.copy2(path, f"{path}.bak-{stamp}")
    with open(path, "r+") as f:  # in place: keeps the inode for Docker bind mounts
        f.seek(0)
        f.write(updated)
        f.truncate()
    print(f"Backup: {path}.bak-{stamp}\n")
    sys.stdout.writelines(difflib.unified_diff(original.splitlines(True), updated.splitlines(True), "before", "after"))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
