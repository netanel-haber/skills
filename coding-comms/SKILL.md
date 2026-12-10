---
name: coding-comms
description: "Write and review text about code: PR and commit messages, reviews, issues, comments, docstrings, release notes, design docs and answers to questions."
---

Follow the user's instructions first, then the project's rules and recent style (such as title prefixes), then this skill. Do every step. If the user has published texts of the same kind, such as merged PR descriptions, read a few recent ones and match their shape.

1. **Read the whole change**, then **list the facts** the reader needs and cannot see in it: what it does, why, costs, limits, what was and was not tested, and measured numbers with their setup. Put each change on its own line. Mark it **major** if a user would notice it or search for it: a new API, platform, format or type, changed behavior or results, a removed feature, or a measured speedup. For a text longer than a PR body, follow "Long texts" below instead of steps 2 to 4.
   Then **choose the framing**. The same change can be told correctly in several ways: by what happens to the data, by who owns it, by the order of events, or by what the user sees. Write two or three framings of what actually changed, two or three sentences each, and keep the one that a technical reader who does not know this code understands with the fewest new terms. The framing only chooses how to say the change: every sentence is still about something that changed, or about what the reader needs to see it, with no narration around it.
2. **Draft** from the template below. Say what happens in the running system, to which data, and why it matters, in things the reader can picture; do not describe the structure of the code (which class has which property, which function calls which). Write very simply: common words, exact technical terms, short, complete sentences with one idea each, active voice. Use the passive when it puts the thing the reader asked about first: "Requests are split between the workers", not "Each worker handles 1/4 of the requests". Do not use the instantaneous present ("I check the logs now"); write "I'll check the logs". To shorten, cut facts, not verbs or articles.
3. **Cut** each sentence that:
   - repeats the code, the diff or the docstrings: types, layouts, encodings, formulas, the contract, and the names of functions, classes and files, unless the change is to that API;
   - explains internals, or why the code is this way (tell the user if no comment gives that reason);
   - explains common knowledge in the field, such as why a cache speeds up reads or a smaller format saves memory;
   - tells the story of your work, or uses sales words such as "robust";
   - uses a metaphor or a made-up phrase, or only says that something matters.
4. **Check.**
   - For each claim, find the code that makes it true, and add its conditions. Mark each fact that you inferred rather than read, and say from what.
   - Write the title last. Name every major change with its scope: "Windows builds for the CLI", not "Windows support". Shorten the words, never the list; above about 90 characters, tell the user to consider splitting the change. Name the change, not its parts: "Add retry support to the upload client", not "Add retry counts and timeouts to the upload client".
   - Start the body with what the change does, not with "This PR".
   - Define each name that the reader may not know, also a name that the change adds, and expand each abbreviation at its first use.
   - Use one word for each thing, and give each word one meaning.
   - In each claim, make the subject a thing that acts when the system runs (the server, the scheduler, a kernel, a request) and the verb what it does (writes, reads, refuses). Do not use a relation verb instead of the action: "is handled by", "goes through", "wraps", "delegates to", or a noun made from a verb ("addressing").
   - Say the usual behavior before what differs ("The server normally ...; here ..."). For each problem, name what the reader would see go wrong: wrong output, a crash, data in the wrong place, less throughput.
   - Delete every code name in your head: the text must still say what happens and why. Give at least one concrete case: a specific request, value or number.
   - Replace "correctly", "properly" and "simply" with what happens, or with a number.
   - Search the draft for each pattern in "Claudisms" below, and rewrite every hit.
   - In "Tested" and "Not tested", name the kind of test (unit test, CI, manual run, benchmark), so that the two cannot contradict each other.
   - Use only the markup that the destination renders. Render the text with the destination's renderer, or with its code if you can run it, and read the output: tables, figures and nested lists. If you cannot, write plain text and tell the user.
   - In anything public, commits included, remove secrets, personal data, internal paths, hosts, ticket IDs and unreleased products. If unsure, treat it as public.
   - Run the cold read (below) on each text of more than about 50 words.
5. **Show** the full draft before you publish, unless you were told to publish. Give the result of the cold read with it. If no one can reply, return the draft unpublished. After each revision, show the whole text again.
6. **After feedback,** find the cause, not the symptom. When a reader does not understand a text, the cause is almost never its length: it is a text that names things instead of saying what they mean. Do not answer by cutting words or by adding words around the same content; say what happens, to which data, and why. Find every instance of the problem that the user pointed out, in the whole work (every text, note and figure), and fix them all. Then run the cold read again, before you reply.

## Long texts

A review overview, a design doc, an explanation of a mechanism or a long answer. Do these steps in order, and do not show the text before step 6 passes. Each step makes a file next to the draft.

1. **The reader.** Write who the reader is (what they know and what they do not) and their questions in the order they will ask them. Include how the parts relate (what each part belongs to, and how many of one go with one of another), "what would it be for my setup?" for each result that depends on a setup, and "why not the obvious alternative?" for each design choice.
2. **The facts, computed.** Read each fact from the code, the config or the source, not from memory or by fitting numbers. Check that each setup you compute is one the system accepts (for example, that the batch size divides by the number of workers). Compute each number with a script from those inputs. The script must reproduce every measured number in the source; when it does not, find out why before you write. Keep the script, and give its inputs in the text.
3. **The outline,** in this order:
   1. What changes and why, in plain words: no number, and no name that a later section defines.
   2. The parts, with their counts and sizes.
   3. The word list: each word with one meaning, what it holds, how it relates to the others, and the reason for each count it states ("4 groups of 8, because …").
   4. If the change replaces a design: the old one and the new one, at the same depth (the same named instance, the same kinds of numbers, each figure captioned), and what was wrong with the old one. Explain a name that describes an order ("layer first") by what comes first in memory or in time, with the address or the sequence. Answer the obvious alternative with numbers.
   5. One worked example: one concrete thing (a request, a file, a packet) followed through the mechanism with real numbers, ending at the measured result.
   6. If a result depends on the setup: the rule (what it depends on, and in which direction), then a table over the setups in the reader's questions, computed by the script, with the measured cases marked.
   7. The rest that the reader asked: the code changes, the tests, the findings.
4. **The draft.** Write each paragraph with only what the paragraphs before it explain. Give each count its reason where it appears ("12 workers: 3 hosts × 4 GPUs"), even if a definition above gave it. Name a part by what it belongs to: "the header of packet 3", not "header 3", when the number belongs to the container. Each "so" and "because" needs its premises earlier in the text. For a reader who does not know the code, leave out the code names they do not need; say what each remaining one is, and use at most one per sentence. Check each general claim ("the cores share one table") against every setup that the text mentions, including the ones it mentions only once. Do not add a reason or a history that you did not read in the source. Use each verb in one direction: if a block holds states, do not also say that a request holds blocks.
5. **Compress** with `sem-compress`: each fact and each explanation once. When a revision adds an answer, replace the weaker explanation of the same thing instead of adding a second one.
   A compression can change what a claim covers ("only with fp8"), so compress before the cold read, never after it. Cut whole explanations, not the premises of a number you keep: its inputs, its rounding and its padding stay next to it, and each number keeps its label (the cache blocks' bytes, not the whole request's).
6. **Cold read.** Give the draft alone to a fresh agent that did not see your work (a new subagent, not a fork) with this prompt: "You are this reader: <the reader, from step 1>. You did not see this work. Read only this text, from the top, one paragraph at a time. Return: 1. each word, name or number used before the text explains it (a later definition does not excuse an earlier use); 2. each sentence that this reader would find hard to parse; 3. each claim that contradicts another or does not follow, after you recompute each derived number; 4. an answer to each of these questions from the text alone, quoting the sentences: <the questions, from step 1>. Write 'not in the text' when no sentence answers it, even if you know the answer; 5. in your own words, what happens, to which data, and why it matters, and each piece of background that you had to assume." In <the reader>, list the terms that the reader already knows, so that the reader does not ask you to define them. Fix every item and every 'not in the text' by replacing the weaker sentence, not by adding one: if the fixes make the text much longer, you added instead of replaced. Count the words before and after each round, and if the count grew, cut until it did not. Compare item 5 with what you meant, and run it again with a new agent until the lists are empty, at most three times; then tell the user what is left. If you cannot start a fresh agent, read the draft as that reader yourself, and tell the user that no cold read ran.
7. **Render and look** (`visual-comms`), then show the text with the results of steps 2 and 6.

For a short text, the cold read is step 6, with a technical reader who does not know this area of the code, the summary and the questions that the text must answer.

## Claudisms

These patterns mark a text as written by a model. Each one is banned, also in chat replies and in notes. A title, a heading and a label in a UI may be a noun phrase (see "Words in a UI" in "Templates"). In a UI, fix a hit by deleting it or by showing it (visual-comms, "Show, don't tell"), not by making it a sentence.

- A noun phrase in place of a sentence, often with a describing phrase after the noun: "The fix, one line.", "Four examples, in order.", "Shared worker code, 18 lines: its own small fix.", "Each PR its own lane." Give each sentence a subject and a verb: "The fix changes one line."
- A colon that announces instead of a verb: "The cause: a stale cache.", "Result: 2x faster.", "Here's the thing:". Write "A stale cache causes it." Use a colon only before a list, a quote or code.
- A denial that no one asked for, to make a contrast: "This is not a rewrite; it is a fix.", "Not a bug, a feature.", "It's not X, it's Y." Say only what it is.
- A dash (— or –) between clauses, and an arrow (→) in place of a verb. Use a period, a comma or a verb.
- A group of three for rhythm: "fast, safe and simple". List the items that are facts, as many as there are.
- A short sentence or fragment for effect: "That's it.", "Simple.", "It works.", "No magic."
- A bold label at the start of a bullet, followed by a fragment: "**Speed:** 2x faster." Write the bullet as a sentence.
- A question that the text then answers: "Why does this matter? Because ...".
- A word that adds weight or tone instead of a fact: "genuinely", "honestly", "actually", "quietly", "crucially", "notably", "essentially", "truly", "real" and "key" as praise ("the real problem", "the key insight"), "load-bearing", "first-class", "sharp", "clean" and "elegant" as praise, "seamless", "robust", "powerful", "comprehensive", "leverage", "delve", "landscape", "journey", "testament", "the catch", "the trick", "under the hood", "out of the box".
- Talk about the text or the talk: "To be clear", "In short", "Put simply", "In other words", "Let me", "Here's what", "It's worth noting", "Great question", "You're right", "Happy to".
- A last line that repeats the point, or a second offer to do more.

## Templates

```
Title: <imperative verb> <every major change, with its scope>
<What it does and why, in one or two sentences.> <Fixes #N.>
- <One sentence for each change a reviewer or user must know. At most three sentences for a new API.>
Tested: <what ran, where, the result, and what was not tested.>
<Only if measured: the setup, then before and after.>
```

Keep a PR or commit body to about 100 words: each bullet one sentence of at most about 20 words, and Tested in one or two sentences. Shorten a longer bullet instead of splitting it. The cold read and review feedback do not raise this budget: define a term in a clause, answer only what this text's reader needs to review or trust the change, and cut something else when a fix adds words. A paragraph makes one point in at most three sentences.

- Answer to a question: the answer first, in the asker's words, at about the question's length. Do not repeat or deny what the asker already said. Asked what to change or what is left: only that list, a line each, and a one-line offer to show the evidence.
- Status: first whether it is done, then what is left and when it will end.
- Words in a UI (a label, a note, a tooltip, a reason): a noun phrase or a short fact ("not checked yet", "2 × 4 GPUs"), never a sentence about the page or how to use it. Show what you can instead (visual-comms, "Show, don't tell").
- Review reply: per point, one to three sentences: what changed and where, or why not. Thank a person at most once.
- Review comment: the problem, why, the fix, and whether it blocks.
- Note for a reviewer next to a change: what it changes and the old behavior, then only what the reviewer must decide or check.
- Maintainer request: what you need, why, and what you tried.
- Issue: the problem as the title. For a bug: what happened, what you expected, versions and a minimal repro. Report security problems privately.
- Code comment: why, only where not obvious.
- Docstring: what it does, plus what the signature hides: units, ranges, errors, side effects.
- Design doc: problem, goals and design, at the depth of similar docs. For a proposal, the rejected alternatives and why.
