---
name: vibecheck
description: "Keeps a coding agent (Claude Code, Codex or another) from hanging: every command and network wait has a deadline, nothing waits for input, and a watchdog reports stuck processes, servers that stop answering and logs that stop growing. Use whenever the agent runs commands, when the user says \"vibecheck\", and when a session hung."
---

> **Usage:** tell Claude Code or Codex, at the start of a session or after a hang:
> `Read netanel.dev/vibe and vibecheck this session`

A session hangs when it waits for something that will not come: a command that never ends, a prompt nobody answers, a reply that never arrives. While it waits, it reads nothing, not even a watchdog's reports. So every wait gets a bound, and a watchdog reports what hangs anyway. Follow these rules for the rest of the session.

`vibecheck.py` is the watchdog. It is next to this file, and at https://raw.githubusercontent.com/netanel-haber/skills/main/vibecheck/vibecheck.py: download it if you read this from a URL. Read its docstring. Run it as `python3 <path>` (or `uv run --no-project --script <path>`).

## Rules

1. **Every command has a deadline.** In the foreground: `timeout -k 5 N <command>`, with N at most 60. `timeout` sends TERM after N seconds, and `-k 5` sends KILL 5 seconds later, for a command that ignores TERM. Anything that may take longer runs in the background, with its own `timeout -k 5 N`, while you keep working. Never block on it, and never poll it with `sleep`.
2. **Nothing waits for input.**
   - stdin: `< /dev/null` for anything that may read it. Never `python3 -` or `cat >` without a heredoc.
   - Pagers and editors: `GIT_PAGER=cat PAGER=cat`, `git commit -m`, `GIT_EDITOR=true`, no `-i` flags.
   - Prompts: `ssh -o BatchMode=yes -o ConnectTimeout=10`, `apt-get -y`, `pip --no-input`, `npx --yes`, `CI=1`.
3. **Nothing waits on the network without a bound:** `curl -m 20`, `timeout=` in every HTTP client, `-o ConnectTimeout` for ssh. A script that waits for a reply (a socket, a browser it drives, a queue) bounds each wait and its whole run. Put the bounds inside the script, in the helper that every caller uses, so that no caller can forget.
4. **Commands that never end on their own run in the background:** dev servers, `tail -f`, `watch`, `--follow`. A server gets a deadline as long as the task (`timeout 4h`). To wait until it is up, use a bounded loop: `for i in $(seq 20); do curl -sfm 2 URL && break; sleep 1; done`.
5. **The watchdog runs while you work.** Run `vibecheck.py watch`, with:
   - `--url` for each server the task depends on;
   - `--quiet PATH=SECONDS` for a job's log that must keep growing. PATH can be a glob, such as `runs/*/node0.log`, for jobs that write a new log for each run. With `--done done,fail`, the watchdog reports DONE once and stops watching a log when its job writes a file named `done` or `fail` next to it;
   - `--allow REGEX` for anything else that is meant to live long; MCP and language servers are allowed already.

   The watchdog sees only this machine's processes. For jobs on other machines (Slurm, Kubernetes), it can watch only their logs on shared storage: make each job write `done` or `fail` next to its log when it ends, and when a log goes quiet, ask the scheduler (`squeue`, `sacct`) whether the job still runs.

   If the agent can turn a background command's output into notifications (Claude Code's Monitor tool), run `watch` that way: start it again each time the monitor expires, and stop it when what it watches has ended. Otherwise, run `vibecheck.py once` after each step that started something.
6. **When it reports, act at once.**
   - Stop what is stuck, with its whole tree: a child can ignore TERM, so end with KILL. Kill only what you can tie to something you started: check its session or process group first (`ps -o pid,sid,pgid,args -p PID`). Never kill by age or by a name pattern: they kill live processes that match, and miss children that renamed themselves.
   - Find which wait had no bound, and fix it where the wait is made: in the script or the shared helper, not in this one call. A command that you add to a file that other scripts source or run, such as a job's settings file, also runs in them: find each one first.
   - Then run it again. Never retry the same command as is, and never just wait longer.
7. **Silence is not progress.** When a background job prints nothing for a long time, check its log and its process.
8. **Leave nothing behind.** Before you finish, stop every background process that you started and that the user did not ask to keep. Say which ones you kept, and why.

## Examples (November 2026: Claude Code 2.1, Codex 0.166)

- Claude Code: the Monitor tool, with `python3 <path>/vibecheck.py watch --url http://127.0.0.1:8000/` and the longest `timeout_ms`, started again each time it expires. Each line it prints arrives as a notification, also while a background command runs.
- Codex: `python3 <path>/vibecheck.py once` after each step. Exit 1 means it found something.
- Jobs on a cluster, each writing `runs/<job>/node0.log` and, when it ends, `runs/<job>/done` or `runs/<job>/fail`: `python3 <path>/vibecheck.py watch --quiet 'runs/*/node0.log=600' --done done,fail`.
- A sandbox that runs each command in its own process namespace hides the agent's process, and the script asks for `--root`. Pass `--root 1`: the script then cannot see the other commands' processes, so only `--url` and `--quiet` work.
