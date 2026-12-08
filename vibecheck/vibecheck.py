#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# ///
"""vibecheck: watches an agent session for stuck processes, servers that stop answering and logs that stop growing.
Prints one line per finding, and nothing when all is well.

    vibecheck.py once  [options]   one check; exit 1 if it found anything
    vibecheck.py watch [options]   a check every --every seconds, forever, printing each finding once. Run it in the
                                   background, or as the agent's monitor, which turns each line it prints into a
                                   notification.

What it finds:
  STUCK  a process that runs past its timeout plus --grace, or that has no timeout and runs past --limit. Its timeout
         is the N of the nearest `timeout N` process: itself, else its nearest ancestor, else the longest one below
         it, since a tool call's shell that runs `timeout 60 make` waits for that `timeout`. A process runs past its
         timeout when the timeout fails, as when `timeout` has no -k and its child ignores TERM. A stuck process whose
         parent is also stuck is not reported, so for a tool call the line shows the agent's shell, whose command line
         says what it ran.
  DOWN   a --url that gives an error or no answer in 5 seconds (and UP when it answers again).
  QUIET  a --quiet PATH=SECONDS file, such as a job's log, that has not grown for SECONDS or does not exist (and LIVE
         when it grows again).

It checks the processes under the agent's process, or under --root PID. The agent's process is the nearest ancestor of
this script whose program name matches --agent: claude or codex by default. It skips itself, its ancestors and its
children, and the command lines that --allow matches: servers and helpers that are meant to live long, such as MCP
servers and language servers.
"""

import argparse
import os
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

# A `timeout` process's command line: `[dir/]timeout [options] N[smhd] command`. -k and -s take a value.
TIMEOUT = re.compile(
    r"^(?:\S*/)?timeout\s+(?:-[ks]\s+\S+\s+|-\S+\s+)*(\d+(?:\.\d+)?)([smhd]?)\s"
)
UNIT = {"": 1, "s": 1, "m": 60, "h": 3600, "d": 86400}

Procs = dict  # pid: (ppid, seconds running, args)


def processes() -> Procs:
    out = subprocess.run(
        ["ps", "-A", "-o", "pid=,ppid=,etime=,args="],
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    )
    # ps can show a process that has just started with a negative age, wrapped to a huge one. No real age is over the
    # uptime, so such an age counts as 0.
    uptime = Path("/proc/uptime")
    longest = float(uptime.read_text().split()[0]) if uptime.exists() else float("inf")
    procs = {}
    for line in out.stdout.splitlines():
        parts = line.split(None, 3)
        if len(parts) >= 3:
            pid, ppid, etime = parts[:3]
            age = seconds(etime)
            procs[int(pid)] = (
                int(ppid),
                age if age <= longest else 0,
                parts[3] if len(parts) > 3 else "",
            )
    return procs


def seconds(etime: str) -> int:
    """ps's etime, [[dd-]hh:]mm:ss, in seconds."""
    days, _, clock = etime.rpartition("-")
    total = 0
    for part in clock.split(":"):
        total = total * 60 + int(part)
    return total + int(days or 0) * 86400


def ancestors(pid: int, procs: Procs) -> list:
    """The pids above pid, nearest first."""
    out, seen = [], {pid}
    while pid in procs and procs[pid][0] not in seen and procs[pid][0] in procs:
        pid = procs[pid][0]
        seen.add(pid)
        out.append(pid)
    return out


def program(args: str) -> str:
    return os.path.basename(args.split(None, 1)[0]) if args else ""


def limit_of(pid: int, procs: Procs):
    """N in seconds if pid runs `timeout N`, else None."""
    m = TIMEOUT.match(procs[pid][2] + " ")
    return float(m[1]) * UNIT[m[2]] if m else None


def deadline(pid: int, procs: Procs):
    """pid's deadline in seconds: the nearest `timeout` process at or above it, else the longest of the `timeout`
    processes below it (it waits for them), else None."""
    for p in [pid, *ancestors(pid, procs)]:
        if (limit := limit_of(p, procs)) is not None:
            return limit
    below = [limit_of(p, procs) for p in procs if pid in ancestors(p, procs)]
    return max((x for x in below if x is not None), default=None)


def shown(args: str, width: int = 160) -> str:
    """A command line in one short line: its start and its end (a tool's shell puts the command last)."""
    args = " ".join(args.split())
    return args if len(args) <= width else args[:50] + " ... " + args[-(width - 55) :]


def stuck(root: int, procs: Procs, me: int, opts) -> list:
    """(pid, line) of each stuck process under root whose parent is not stuck."""
    skip = {me, *ancestors(me, procs)}
    allow = re.compile(opts.allow)
    over = {}
    for pid, (_, secs, args) in procs.items():
        above = ancestors(pid, procs)
        # me in above: this script's own ps.
        if root not in above or pid in skip or me in above or allow.search(args):
            continue
        limit = deadline(pid, procs)
        if limit is None:
            bound, why = opts.limit, f"with no timeout, past {opts.limit}s"
        else:
            bound, why = limit + opts.grace, f"past its timeout of {limit:g}s"
        if secs > bound:
            over[pid] = (
                f"STUCK pid {pid}, running {secs}s, {why}: {shown(args)}"
                "  -> kill it, or find what it waits on"
            )
    return [(pid, line) for pid, line in over.items() if procs[pid][0] not in over]


def answers(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=5):
            return True
    except Exception:  # noqa: BLE001
        return False


def check(opts, state: dict) -> list:
    """The lines to print now: new findings, and things that recovered. state, kept across checks: for each stuck pid,
    --url and --quiet path, whether its last line reported a problem."""
    procs, me = processes(), os.getpid()
    root = opts.root or next(
        (
            p
            for p in ancestors(me, procs)
            if re.fullmatch(opts.agent, program(procs[p][2]))
        ),
        None,
    )
    if root is None:
        return [
            f"vibecheck: no ancestor of pid {me} runs {opts.agent}: pass --root PID"
        ]
    lines = []
    for pid, line in stuck(root, procs, me, opts):
        if pid not in state:
            state[pid] = True
            lines.append(line)
    for url in opts.url:
        down = not answers(url)
        if down == state.get(url, False):
            continue
        state[url] = down
        lines.append(
            f"DOWN {url} gave an error or no answer in 5s" if down else f"UP {url} answers again"
        )
    for spec in opts.quiet:
        path, _, secs = spec.rpartition("=")
        try:
            idle = time.time() - os.stat(path).st_mtime
        except OSError:
            idle = float("inf")
        quiet = idle > float(secs)
        if quiet == state.get(path, False):
            continue
        state[path] = quiet
        lines.append(
            f"QUIET {path} has not grown for {secs}s"
            if quiet
            else f"LIVE {path} grows again"
        )
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("mode", choices=["once", "watch"])
    parser.add_argument(
        "--every",
        type=float,
        default=60,
        help="seconds between checks in watch mode (%(default)s)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=120,
        help="seconds a process with no timeout may run (%(default)s)",
    )
    parser.add_argument(
        "--grace",
        type=int,
        default=30,
        help="seconds past its timeout before a process is stuck (%(default)s)",
    )
    parser.add_argument(
        "--agent",
        default=r"claude|codex",
        help="regex of the agent's program name (%(default)s)",
    )
    parser.add_argument(
        "--root",
        type=int,
        help="check the processes under this pid, not under the agent's process",
    )
    parser.add_argument(
        "--allow",
        default=r"mcp|language[-_]server|lsp\b|vibecheck",
        help="regex of command lines that may live long (%(default)s)",
    )
    parser.add_argument(
        "--url", action="append", default=[], help="a URL that must answer (repeatable)"
    )
    parser.add_argument(
        "--quiet",
        action="append",
        default=[],
        help="PATH=SECONDS: a file that must keep growing",
    )
    opts = parser.parse_args()
    state: dict = {}
    while True:
        lines = check(opts, state)
        for line in lines:
            print(line, flush=True)
        if opts.mode == "once":
            return 1 if lines else 0
        time.sleep(opts.every)


if __name__ == "__main__":
    sys.exit(main())
