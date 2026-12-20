"""Print a versioned reading list from the MSP reference graph."""

import argparse
from collections import deque
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib
from urllib.error import URLError
from urllib.request import urlopen

REPOS = {"msp": "core/msp", "msn": "studio/msn", "msm": "studio/msm",
         "msa": "assembly/msa", "mst": "catalog/mst"}
STABLE = re.compile(r"refs/tags/v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def latest(lines):
    """Select numeric SemVer and peel signed/annotated tags to commits."""
    refs = {ref: sha for sha, ref in (line.split() for line in lines.splitlines())}
    stable = {tuple(map(int, m.groups())): ref for ref in refs
              if (m := STABLE.fullmatch(ref))}
    if not stable:
        raise ValueError("no stable protocol tag")
    ref = stable[max(stable)]
    return ref.removeprefix("refs/tags/"), refs.get(ref + "^{}", refs[ref])


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=40,
                                   env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})


def check_edition(key, tag, heading):
    edition = re.escape(tag.removeprefix("v"))
    if not re.search(rf"\b{key.upper()} {edition}(?![\w.+-])", heading):
        raise ValueError(f"paper heading does not match {key} {tag}")


def resolve(key, workspace):
    folder = "sigil" if key == "msp" else "msd"
    github = f"https://github.com/microships/{key}"
    source = f"{folder}/intro.md"
    if workspace:
        root = (workspace / REPOS[key]).resolve()
        if Path(git("-C", root, "rev-parse", "--show-toplevel").strip()).resolve() != root:
            raise ValueError(f"missing checkout for {key}")
        raw = (root / folder / "index.toml").read_text(encoding="utf-8")
        refs = git("-C", root, "show-ref", "--tags", "--dereference")
    else:
        url = f"https://raw.githubusercontent.com/microships/{key}/main/{folder}/index.toml"
        with urlopen(url, timeout=20) as response:
            raw = response.read(65537)
        if len(raw) > 65536:
            raise ValueError("oversized reference index")
        raw = raw.decode("utf-8")
        refs = git("ls-remote", "--tags", github + ".git")
    index = tomllib.loads(raw)
    doc = index["document"]
    if (index["format"], doc["key"], doc["github"], doc["source"]) != (1, key, github, source):
        raise ValueError(f"unexpected index for {key}")
    tag, commit = latest(refs)
    if not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError(f"unexpected revision for {key}")
    if workspace:
        heading = git("-C", root, "show", f"{commit}:{source}")[:1024]
    else:
        url = f"https://raw.githubusercontent.com/microships/{key}/{commit}/{source}"
        with urlopen(url, timeout=20) as paper:
            heading = paper.read(1024).decode("utf-8", errors="replace")
    check_edition(key, tag, heading)
    return index, tag, f"{github}/blob/{commit}/{source}"


def index_url(key):
    folder = "sigil" if key == "msp" else "msd"
    return f"https://github.com/microships/{key}/blob/main/{folder}/index.toml"


def walk(workspace):
    """Resolve each protocol once in breadth-first order, retaining back edges."""
    queue = deque(["msp"])
    discovered = {"msp"}
    protocols = []
    while queue:
        key = queue.popleft()
        index, tag, link = resolve(key, workspace)
        topics = {}
        for target, edge in index["references"].items():
            if (target not in REPOS or
                    edge["github"] != f"https://github.com/microships/{target}" or
                    edge["index"] != index_url(target) or
                    edge["selection"] != "latest-stable"):
                raise ValueError(f"invalid reference from {key} to {target}")
            topic = edge["topic"]
            if not isinstance(topic, str) or not topic.strip():
                raise ValueError(f"missing topic from {key} to {target}")
            topics[target] = topic
            if target not in discovered:
                discovered.add(target)
                queue.append(target)
        protocols.append({
            "key": key,
            "phase": index["document"]["phase"],
            "index": index_url(key),
            "tag": tag,
            "source": link,
            "references": topics,
        })
    missing = set(REPOS) - discovered
    if missing:
        raise ValueError(f"unreachable protocols: {sorted(missing)}")
    return protocols


def reading_list(workspace, context=False):
    # Validate the whole graph before emitting anything for an assistant to reuse.
    protocols = walk(workspace)
    if context:
        return json.dumps({
            "selection": "latest-stable",
            "origin": "workspace" if workspace else "github",
            "protocols": protocols,
        }, ensure_ascii=False, indent=2)
    return "\n".join(
        f"- [{p['key'].upper()} {p['tag']}]({p['source']})" for p in protocols
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, help="use local checkouts and tags")
    parser.add_argument("--context", action="store_true",
                        help="emit a compact JSON map of phases, sources and reference topics")
    args = parser.parse_args()
    try:
        print(reading_list(args.workspace, args.context))
    except (OSError, URLError, KeyError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"Onboarding incomplete: {exc}. Check access or use --workspace.")
