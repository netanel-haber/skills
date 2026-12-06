---
name: coding-comms
description: "Write and review text about code: PR and commit messages, reviews, issues, comments, docstrings, release notes, design docs and answers to questions."
---

Follow the user's instructions first, then the project's rules and recent style (such as title prefixes), then this skill. Do every step. If the user has published texts of the same kind, such as merged PR descriptions, read a few recent ones and match their shape.

1. **Read the whole change**, then **list the facts** the reader needs and cannot see in it: what it does, why, costs, limits, what was and was not tested, and measured numbers with their setup. Put each change on its own line. Mark it **major** if a user would notice it or search for it: a new API, platform, format or type, changed behavior or results, a removed feature, or a measured speedup. For a text longer than a PR body, such as a review overview, a design doc or a long answer, also write down, in a file next to the draft, who the reader is (what they know and what they do not) and the reader's questions in the order they will ask them. Include how the parts relate: whose each thing is, and how many of one go with one of another. Answer the questions in that order. The first answer is what the change does and why, in general terms.
2. **Draft** from the template below. Write very simply: common words, exact technical terms, short, complete sentences with one idea each, active voice. Use the passive when it puts the thing the reader asked about first: "Requests are split between the workers", not "Each worker handles 1/4 of the requests". Do not use the instantaneous present ("I check the logs now"); write "I'll check the logs". To shorten, cut facts, not verbs or articles.
3. **Cut** each sentence that:
   - repeats the code, the diff or the docstrings: types, layouts, encodings, formulas, the contract, and the names of functions, classes and files, unless the change is to that API;
   - explains internals, or why the code is this way (tell the user if no comment gives that reason);
   - explains common knowledge in the field, such as why a cache speeds up reads or a smaller format saves memory;
   - tells the story of your work, or uses sales words such as "robust";
   - uses a metaphor or a made-up phrase, or only says that something matters.
4. **Check.**
   - For each claim, find the code that makes it true, and add its conditions.
   - Write the title last. Name every major change with its scope: "Windows builds for the CLI", not "Windows support". Shorten the words, never the list; above about 90 characters, tell the user to consider splitting the change. Name the change, not its parts: "Add retry support to the upload client", not "Add retry counts and timeouts to the upload client".
   - Start the body with what the change does, not with "This PR".
   - Define each name that the reader may not know, also a name that the change itself adds. Expand each abbreviation at its first use, and say in one sentence what each named part does. Define each thing by what it holds and by how it relates to the others: whose it is, and how many there are of it for each of another ("one request per block; several blocks per request").
   - For each "so" and "because", make sure that each premise is in the text before it. A premise that only you know is a gap.
   - Read the text in order, one paragraph at a time, with only what came before it. Each word, name and number must already be explained when it first appears. Keep the opening free of numbers and names that only later sections explain: say what changes and why in plain words, and leave the mechanism to the sections after the definitions.
   - Explain a mechanism with one worked example before the general terms: follow one concrete thing (a request, a file, a packet) through it, with real numbers and the reason for each step. Use each verb in one direction: if a block holds states, do not also say that a request holds blocks.
   - Use one word for each thing, and give each word one meaning. If the code or the field uses several words for one thing, pick one, define it once, and use only it.
   - Give a result that depends on the setup as a rule first: what it depends on, and in which direction. Then give the measured cases as examples, each with its setup. Never open with one measured case.
   - Each number that the text derives must follow from the numbers it gives: state the inputs, the rounding and the padding. Label each estimate, and say what it assumes. Mark each fact that you inferred rather than read, and say from what.
   - In "Tested" and "Not tested", name the kind of test (unit test, CI, manual run, benchmark), so that the two cannot contradict each other.
   - **Cold read.** Give the draft alone to a fresh agent that did not see your work (a new subagent, not a fork) with this prompt: "You are this reader: <who the reader is, from step 1>. You did not see this work. Read only this text. Return: 1. in your own words, what the change does, why, and when it matters; 2. each word, sentence, number or figure that you could not follow or had to guess, quoted, with what was missing; 3. each claim that contradicts another one or does not follow from the text before it. Recompute each number that the text derives from its other numbers. Assume only what this reader knows. Read in order, and list each word, name or number that is used before the text explains it. 4. Answer each of these questions from the text alone, and quote the sentences that answer it: <the reader's questions, from step 1>. Write 'not in the text' when no sentence answers it, even if you know the answer." Fix each item of lists 2 and 3 and each answer 'not in the text', and run it again with a new agent until they are empty, at most three times; then tell the user what is left. If you cannot start a fresh agent, read the draft as that reader yourself, and tell the user that no cold read ran. Do this for each text of more than about 50 words.
   - Use only the markup that the destination renders. Render the text with the destination's renderer, or with its code if you can run it, and read the output: tables, figures and nested lists. If you cannot, write plain text and tell the user.
   - In anything public, commits included, remove secrets, personal data, internal paths, hosts, ticket IDs and unreleased products. If unsure, treat it as public.
5. **Show** the full draft before you publish, unless you were told to publish. Give the result of the cold read with it. If no one can reply, return the draft unpublished. After each revision, show the whole text again.
6. **After feedback,** find every instance of the problem that the user pointed out, in the whole work (every text, note and figure), and fix them all. Then run the cold read again, before you reply.

## Templates

```
Title: <imperative verb> <every major change, with its scope>
<What it does and why, in one or two sentences.> <Fixes #N.>
- <One sentence for each change a reviewer or user must know. At most three sentences for a new API.>
Tested: <what ran, where, the result, and what was not tested.>
<Only if measured: the setup, then before and after.>
```

Keep a PR or commit body to about 100 words: each bullet one sentence of at most about 20 words, and Tested in one or two sentences. Shorten a longer bullet instead of splitting it.

- Answer to a question: the answer first, in the asker's words, at about the question's length. Do not repeat or deny what the asker already said. Asked what to change or what is left: only that list, a line each, and a one-line offer to show the evidence.
- Status: first whether it is done, then what is left and when it will end.
- Words in a UI (a label, a note, a tooltip, a reason): a noun phrase or a short fact ("not checked yet", "2 × 4 GPUs"), never a sentence about the page or how to use it.
- Review reply: per point, one to three sentences: what changed and where, or why not. Thank a person at most once.
- Review comment: the problem, why, the fix, and whether it blocks.
- Note for a reviewer next to a change: what it changes and the old behavior, then only what the reviewer must decide or check.
- Maintainer request: what you need, why, and what you tried.
- Issue: the problem as the title. For a bug: what happened, what you expected, versions and a minimal repro. Report security problems privately.
- Code comment: why, only where not obvious.
- Docstring: what it does, plus what the signature hides: units, ranges, errors, side effects.
- Design doc: problem, goals and design, at the depth of similar docs. For a proposal, the rejected alternatives and why.
