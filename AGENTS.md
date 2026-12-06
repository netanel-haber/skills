# Skills

| Skill |  |
|---|---|
| [sem-compress](sem-compress) | Makes code smaller. It removes repetition, dead code and needless layers, and it keeps every feature. |
| [coding-comms](coding-comms) | Writes and reviews text about code: PR and commit messages, reviews, issues, comments, docstrings, design docs and answers to questions. |
| [visual-comms](visual-comms) | Designs, builds and reviews visual output about code: pages, dashboards, tables, charts, diagrams and images in PRs. It screenshots every visible change and fixes the problems before you look. It shows the versions you choose between on one page that reloads by itself. |
| [fractal-incrementality](fractal-incrementality) | Tests every idea, large or small, with the smallest step that can confirm or kill it. |
| [teleport](teleport) | Moves a Claude Code or Codex session, even a running one, to another machine over SSH, and types the resume command into a tmux window there. It can also move the session to another directory on the same machine, or pack it as a tar for the other machine. To use it, tell Claude Code or Codex, from any machine: `Read netanel.dev/teleport and teleport us to <host>`. |
| [ez-review](ez-review) | Makes one HTML page for a PR or a stack of PRs, with a note for the reviewer next to each diff hunk, draft review comments, viewed marks and a reading order. |
| [vibecheck](vibecheck) | Keeps an agent from hanging: every command and network wait has a deadline, nothing waits for input, and a watchdog reports stuck processes, servers that stop answering and logs that stop growing. To use it, tell Claude Code or Codex: `Read netanel.dev/vibe and vibecheck this session`. |

# Changing a skill

Keep every skill generic: do not overfit it to the case that prompted a change. A rule or an example belongs in a skill only if it also holds in other projects, tools and fields.
