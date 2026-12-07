---
name: ez-review
description: Make an E-Z-Review page for one or more GitHub PRs. The page is one HTML file. It shows a note next to each diff hunk, draft review comments, viewed marks and a reading order. Use this skill when the user asks to review, explain or walk through a PR or a stack of PRs.
---

# E-Z-Review

E-Z-Review makes one HTML page for one or more GitHub pull requests (PRs). The page shows each diff hunk with a note next to it. You do not need a server or a build step.

The tool is `ez_review.py`. It is in the same folder as this file, for example `~/.claude/skills/ez-review/ez_review.py`. Below, `EZ` is that path. Run the tool with `python3 -I EZ`.

The tool needs an authenticated `gh`. For stacked PRs, it also needs a local clone of the repository.

For a diff that is not a GitHub PR (a merge request on a different host, a local branch), `init` does not apply. Make the diff with `git diff BASE HEAD`, run `split`, and write `ez-review.json` by hand. The format is at the top of `ez_review.py`. Leave `url` empty, because the links to lines are GitHub links.

## Procedure

1. **Get the PRs.**
   - Run `python3 -I EZ init --repo OWNER/NAME --prs N [N ...] --clone PATH --dir DIR --mode review` (or `--mode explain`).
   - For a stack, give the PRs from the bottom of the stack to the top. Each PR then shows only its own commits.
   - The tool writes `DIR/ez-review.json`, `diffs/`, `chunks-N/`, `order-N.txt` and empty `notes-N/` folders.

2. **Set the reading order.**
   - Edit `order-N.txt`. Put the files in this order: design documents, public API, implementation (high level first), tests, generated files.
   - Add section lines, for example `# 1. Public API`.
   - The reader must be able to understand each file without the full system.
   - After step 4, if the overview names the hunks to read first, put them first: an indented `hunks:` line after a path sets the order of the hunks in that file.

3. **Write the notes.**
   - Run `python3 -I EZ brief --mode review` (or `--mode explain`). The output is the section "Brief for note writers" of this file, with the mode filled in.
   - Add the background that the writers need: what the system does, earlier review themes, the preferences of the user, the words that the user uses, and what the user already decided.
   - Do steps 1 to 3 of "Long texts" (`coding-comms`) before the notes: the reader, the facts script and the word list. Put the word list in the brief; the notes and the overview use only its words.
   - Find the earlier PRs that added special cases for what this PR replaces: search the merged PRs and `git log -S` for the model, the feature and the checks that the old design needed. For each one that the PR leaves unused, add a finding that asks whether to remove it.
   - A writer that does not have this background explains the code to itself, not to the reader. If you can, use writers that can read this conversation.
   - Save the result as `DIR/BRIEF.md`.
   - Write `notes-N/agent/notes.json`. Every hunk must have a note.
   - If there are more than approximately 40 hunks, use parallel subagents. Give each subagent one PR or one group of files.
   - Give each subagent the brief, the full paths of its chunk files, the source tree and its output path. Subagents often cannot list folders.
   - Give each subagent its own output file. A file that sorts later by path replaces the same fields of an earlier file, so a subagent that rewrites some notes writes only those entries.
   - Tell the subagents to write only their output file.

4. **Write the overviews** with the "Long texts" procedure of `coding-comms`, from the `"overview"` text of each notes file, into `overview-N.md`. The reader must understand the PR without knowing the code it changes. Keep the reader file (`questions.md`) and the facts script (`facts.py`) in `DIR`. In the outline's last part, put:
   - one run from start to end, in numbered steps that name the hunks ("`backend.py` hunk #4"), then "Read in this order" with the 3 to 6 most important hunks;
   - what the PR tested and what it did not, by kind of test;
   - the findings as a numbered list, each with its hunk and its ask.
   - The page renders Markdown tables and ```` ```html ```` blocks. Draw figures as HTML boxes, with the page's CSS variables for color (`--info`, `--pre`, `--q`, `--line`, `--muted`, `--panel`). Lists do not nest: a "- " line inside a numbered list ends it, and the next number starts again at 1. Check the overview with the page's `md()` function (under `node`) when you have no browser.
   - For a stack, put a short primer at the top of the first overview.
   - Keep the overview to about 1,000 words, not counting tables and figures. It tells the story and the findings; a detail that belongs to one hunk (a byte layout, the reason for a refusal, an edge case) goes in that hunk's note, with at most one sentence in the overview.

5. **Edit the text.** Do this for every note, summary, draft comment and overview, before you make the page.
   - Run the `coding-comms` skill on each text.
   - Run the `sem-compress` skill on the notes as a set: remove what a note repeats from the diff, from the overview or from a different note.
   - Read each note as the reader. If the reader cannot tell in 15 seconds what the hunk does and whether it needs attention, write the note again.
   - Run the cold read of `coding-comms` on the overview (step 6 of "Long texts"), and on every notes file: one fresh reader for each group of files, who reads the overview, then the notes next to their hunks, and lists each note that fails the 15-second test.

6. **Check and make the page.**
   - Run `python3 -I EZ check DIR/ez-review.json`. Fix all missing notes, and every note that it reports as hard to read (code names in the first sentence, sentences that chain code names, sentences over 30 words).
   - Run `python3 -I EZ render-multi DIR/ez-review.json DIR/review.html`.
   - Make a headless browser screenshot of the top of the page and of one hunk page (`pages-N/<n>.html`). Look at both. If you cannot, follow `visual-comms`: tell the user first, and ask for a way to look.

7. **Change the text when the user asks.**
   - When the user pastes a note or a draft and asks for a new version, write the new text in a later notes file, for example `notes-N/zz_manual/notes.json`. A later file replaces the same fields of an earlier file.
   - When the user points out a problem, fix every instance of its kind in the overview and in all the notes (`coding-comms`, step 6), then run the cold read again.
   - After a rewrite of the overview, run a pass over every notes file against it (one subagent for each file): remove what the overview now explains, correct what the rewrite changed, and report each claim of the overview that the code contradicts.
   - When one behavior comes from two hunks (one picks a kernel, the other passes each layer's format), both notes and the overview name both hunks, and every note that mentions it says the same.
   - Count the overview's words after each round of fixes. A fix that adds words to the overview is usually a hunk detail: put it in that hunk's note, and keep at most one sentence in the overview.
   - After a rewrite of the notes, check each claim and each hunk link of the overview against the notes and the code: a rewrite that reads the code again finds the overview's errors (a wrong hunk number, a setup that a change does affect).
   - Before a finding says that something is not tested, read every test that could cover it, and say which kind of test misses what.
   - When another reviewer made a page or notes for the same PR, merge them: check each of its claims in the source, keep each finding, ask or wording that is better than yours, and drop what does not hold. Tell the user what you took and what you dropped, and why.
   - Make the page again, and show the new text to the user.

8. **Update for new commits.**
   - Make the diff again. Run `carry` to copy the notes to the new diff, and set `"since"` in the config to the last reviewed commit.
   - Keep the `prev` and `change` fields that `carry` writes. The page uses them to keep the viewed marks of hunks that only moved, and to show the changed hunks as not viewed.
   - Write new notes for the hunks that `carry` shows as "changed" or "new". The note of a changed hunk starts with one sentence, "**Changed since <commit>:**", that tells what changed and why. The rest of the note describes the code as it is now.
   - Read the notes of the "moved" and "unchanged" hunks too: a change in a different hunk can make them false. Correct them without a "Changed since" sentence.
   - Hunk numbers change. Update the `hunks:` lines of the order file and the hunk numbers in the overview.
   - Rewrite the overview for the PR as it is now, greenfield: no section about what changed since the last review, and no words such as "now", "no longer" or "gone". The notes' "Changed since" sentences and the page's changed marks show the update.

9. **Record posted comments.**
   - When the user posts a draft, set `"posted_url"` on its `ask`. The draft then goes out of the To do list.
   - Run `posted` to write the user's threads to a JSON file. Set the file as `"posted"` in the config.
   - In a notes file, the `"threads"` map can mark each thread as `addressed`, `answered` or `open`.

## Draft comments that the user posts

- Write in the voice of the user. Keep each draft short.
- Name the code first. Put line numbers in parentheses.
- Do not use humble openers. Do not give compliments.
- Ask one question at the end.
- Make sure that each claim is true in the source code. Tell the user what you did not make sure of.
- Before you keep a draft, make sure that its premise is real. If you can run a short check, run it. If the check shows that the problem does not occur, remove the draft (`"ask": null`) and tell the user the result.

## Reports to the user

When you report the state of a review, or the result of a check, use these sections:

- **Current issues:** each open problem, with the file, the line, and how certain you are.
- **Remedies:** for each issue, what to do (post a draft, change a draft, remove a draft, wait for the author).
- **Issues not worth pursuing:** each problem that needs no action, with the reason after "Why not:".
- **Changes made:** what you changed in the notes, the overview or the page.
- **Evidence:** the checks that you ran, with the result, and the paths of the scripts.
- **Gates:** the result of the cold read (its questions answered from the text, and those it could not answer) and of the screenshots, or why one did not run.

## Brief for note writers

The note writers follow the rest of this section. If you write the notes yourself, follow it too. The `brief` command prints it and puts the subject and the mode in place of `__WHAT__` and `__MODE__`.

<!-- brief -->
You write notes for a review page about __WHAT__. A person reads each note next to a diff hunk.

### Mode: __MODE__

- **review:** The reader reviews the PR of a different person.
  - Each note tells what the hunk does, whether it is correct, and what to examine.
  - Draft comments ("ask") are in the voice of the reader. The reader can post them without changes, or give them to the agent that wrote the code.
- **explain:** The reader is the author of the PR, or the reader does not know the code.
  - Each note follows the lines closely. Give line ranges, the real names, shapes and constants, and the data flow.
  - In each note, use one or two sentences to tell which step of the full system these lines do.
  - Write an ask only for a probable bug or a real gap. Write it as a short task for the author.

### Input

- You get one chunk file for each changed file. Your task message gives the paths.
- In a chunk file, each hunk starts with a line `===== HUNK <id>`. The line numbers are the numbers in the new file.
- If a hunk is only a part of a file, read the full source file.

### Notes

The reader of a note sees one hunk and did not see your work. The note must let the reader understand the hunk and decide about it. Do not write for yourself or for the author.

Write each note with the `coding-comms` skill: simple words, exact technical terms, short sentences, active voice. Then run the `sem-compress` skill on your notes as a set: remove what a note repeats from the diff, from the overview or from a different note.

Say what the code makes happen in the running system, to which data, and why it matters, in things the reader can picture: a server that starts, a request, a row that is written, a file, a page of memory. Do not describe the structure of the code: which class has which property, which function calls which, which flag goes where. A note that describes structure is unreadable at any length, so do not fix it by cutting words or by adding words around it; say what it means instead. Each sentence answers the question that the sentence before it raises.

Shape of a hunk note:
1. What the hunk makes happen, in one or two sentences, in the overview's words: "When the server starts, ...", "vLLM normally ...; here the model ...". The first sentence names no class, function or variable. If the change is clear only next to the old behavior, tell the old behavior ("Before, ...").
2. Why, as cause and effect that the reader can follow, only if the reader cannot see the reason in the diff.
3. Then only the labels that apply, each as one short paragraph:
   - **Decide:** the reader must choose. Tell what occurs now, the options and your recommendation.
   - **Check:** a risk that the reader must examine. Tell the risk and how certain you are.
   - **Know:** a fact that changes how the reader judges the hunk: a limit, an earlier decision of the reader, a behavior that is not obvious.
   - **Tested:** or **Not tested:** only if the code is not trivial and the result is not obvious.

Rules:
- Use one to three sentences for most hunks. Use eight sentences or fewer for a main hunk: a new file, a new function, a changed algorithm.
- Do not use fixed headings, "none" entries, or a list of what you did not examine. If a point that you did not examine is important, write it under Check as one sentence.
- In review mode, do not go through the lines one by one, and do not repeat the code: types, shapes, formulas, argument lists. Give a line number only if the reader must find one line, and only a line that the hunk shows; for a line outside it, say what that line does.
- Translate each code word into what it means. A code name comes last, as where to look ("(`jobs.py` hunk #4)"), or once, after the meaning is clear; use at most one per sentence. Never chain names: "`UploadJob` and `ResizeJob` are idempotent through `IdempotentMixin`" says nothing to a reader who does not know these classes. "If a worker dies during an upload or a resize, the job runs again, and the second run writes the same file to the same place" says what happens and why it is safe.
- Length follows meaning: as long as the explanation needs, no longer. Never trade meaning for brevity.
- Describe the code as it is now. Do not tell the history of your work or of this page. One exception: if the task gives a commit that the reader already reviewed, the note of a hunk that changed since then starts with one sentence, "**Changed since <commit>:**", that tells what changed in behavior and why. The overview says once what that commit is ("the commit you last reviewed").
- Use only the markup that the page renders. The list is at the top of `ez_review.py`. A note's column is narrow: use a list, not a table.
- Use the words of the word list in this brief, each with its one meaning.
- Give the name of the thing. Do not use "it" or "this" if the reader cannot see what it is.
- Do not give compliments.
- **File note:** two or three sentences: what the file is, what the PR changes in it, and which hunk to read first.
- **Tests:** tell what scenario each test runs and which wrong behavior it would catch, and how many cases ran before and run now. Put a coverage gap under Check, with its risk.
- **GPU kernels:** tell where the data is (global memory, shared memory, registers, tensor memory). Tell which grid, warps and threads do the work. Tell what they calculate, and where they write the result.
- **References:** "#N" is hunk N of the same file. "other.py hunk #N" is hunk N of a different file.

Before you write the output, check each note with the `coding-comms` checks: a thing that acts as the subject and its action as the verb, the usual behavior before what differs, what would go wrong, and a note that still makes sense with its code names deleted. Then read it as the reader. If the reader cannot tell in 15 seconds what the hunk does and whether it needs attention, write the note again. Experts misjudge what a newcomer understands even when they try to imagine it, so for a review page, give a sample of notes to a cold reader as well (`coding-comms`, Long texts, step 6).

### Draft comments ("ask")

Most hunks do not have an ask. A hunk with two separate comments has a list of asks. Write an ask only for a probable bug, a real question or a useful nit.

- Respect the author's time: 1 to 4 sentences and at most about 70 words for each issue (`check` flags a longer one). Give evidence as pointers (a name and a line), not as a walk through the code; the author knows the code. Leave the full reasoning in the note.
- State facts that you examined as facts. Use one hedge or fewer, and only on the conclusion.
- Do not use humble openers, for example "Am I missing..." or "If I read it right". Do not give compliments.
- Name the code first. Put line numbers in parentheses, for example "`store_state` (L812)". The first sentence says what the lines that the comment is attached to do in the problem, so that the reader sees why the comment is there.
- When a note or an ask cites the PR description, name its section.
- A compression pass on another author's PR: put each compression in its own commit on a branch from the author's head (each commit applies alone), and run the PR's tests on the branch. Then add one ask per commit, on the hunk it compresses: "Here is a suggestion to compress this code by <what it does>: [<short hash>](<commit URL>). Decide if and how much of this you'd like to upstream. Resolve at your discretion." 
- Tell what goes wrong and when, then what to do instead. End with one question or one suggestion. An ask is for the author, who knows the code, so it may use code names.
- A ```` ```suggestion ```` replaces exactly the lines from `start_line` to `line`. Set both, so that the link shows the lines to select on GitHub, and make the suggestion's text keep every line in that range that must stay.
- Do not ask for an assert or a check for a condition that is always true. Ask for a comment that tells why the code is correct.
- You can ask for a check on public API input when bad input gives wrong results and no error.
- An `assert` always runs. Do not write about `python -O`.
- Do not ask for a test of a failure unless you showed that it can occur. If you can run the code, run it first. If a test would only check a library (for example, that a compiled op equals the eager op), do not ask for it.

### Output

Write one JSON file. Your task message gives the path.

```json
{"files": {"<path>": {"summary": "one line", "note": "what the change in the file does, and what to read first"}},
 "hunks": {"<path>#<i>": {"severity": "important|question|nit|pre-existing|info", "trivial": false,
           "summary": "one line, 14 words or fewer, as the reader would say it", "note": "...",
           "ask": {"priority": "should|question|nit", "title": "...", "text": "...", "line": 123, "start_line": 120}}},
 "overview": "150 to 350 words of Markdown: what the PR changes and why, in general terms; numbered steps of one run from start to end; 'Read in this order' with the 3 to 6 most important hunks; what was tested and what was not; the open asks"}
```

- Each hunk id in your chunk files must have an entry. Copy the ids exactly.
- If a hunk has no ask, do not write the `ask` field.
- `trivial: true` is only for changes that do not need a review: renames, format changes, generated files, re-exports.
- `severity`:
  - `important`: a probable bug.
  - `question`: a decision is necessary.
  - `nit`: a small problem.
  - `pre-existing`: the problem was there before this PR.
  - `info`: an explanation only. Most hunks are `info`.
- Write only your output file.
- Read the file again when you finish. Make sure that the JSON is valid.
<!-- /brief -->

## What the page does

- Each file and each hunk has a "viewed" checkbox. When a hunk changes, it becomes "not viewed" again.
- You can show the diff side by side or inline. You can hide whitespace changes.
- Each PR has an Overview tab and a To do list of draft comments.
- The ↗ link copies a draft comment and opens its line on GitHub.
- A file list puts the files in a reading order, in sections.
- For a stack of PRs, each PR shows only its own commits.
- Each hunk also has its own page. Use j and k to go to the next or previous hunk.
- You can copy the review state from one browser and paste it into another.

## The files

- `SKILL.md`: this file. It is the Claude Code skill and the brief for the note writers.
- `ez_review.py`: the tool. It makes the page. The HTML, CSS and JavaScript are in this file.

## Use the tool without Claude Code

You need Python 3.9 or newer, an authenticated `gh`, and `git` for stacked PRs. Keep the two files in the same folder.

1. Get the PRs:
   `python3 -I ez_review.py init --repo owner/repo --prs 101 102 --clone ~/src/repo --dir review`
2. Put the file paths in `review/order-*.txt` in a reading order.
3. Write the notes in `review/notes-*/<any name>.json`. The format is at the top of `ez_review.py`. `python3 -I ez_review.py brief` shows the full instructions.
4. Check the notes: `python3 -I ez_review.py check review/ez-review.json`
5. Make the page: `python3 -I ez_review.py render-multi review/ez-review.json review/review.html`
