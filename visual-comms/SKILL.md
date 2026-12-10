---
name: visual-comms
description: "Design, build and review visual output about technical work (pages, dashboards, tools, tables, charts, diagrams, images in PRs and docs), and look at every visible change before the user does. Iterate with the user in rounds on anything they judge by eye."
---

Follow the user's instructions first, then the host project's look and rules, then this skill. Do every step. For the words on the page, use coding-comms. Part 1, Comms, is what goes on the page. Part 2, Loop, is how you look at it and iterate with the user.

# Comms

1. **Read the data and the host.**
   - Write down the reader's questions in the order they ask them. The first answer goes at the top.
   - For each answer, list the facts with their units, conditions, versions, dates and sources. Mark each estimate and each piece of sample data.
   - Read the host in a browser: its CSS tokens, components and states. Reuse them. With no host, use one light theme and the system fonts.
2. **Choose one form for each fact,** and show each fact once. Show, don't tell (see "Show, don't tell" below).
   - One result: the number, its unit and its status, with its conditions next to it.
   - A few values to compare: a table. A trend or a tradeoff: a chart.
   - A flow or a layout: boxes in HTML or SVG where the destination shows them, to scale when the sizes are the point. Use a plain-text diagram only where nothing else renders. Label a figure with the same words and the same named instance as the text next to it ("block 1", "c0"). A label must not read as belonging to its row or column when it does not ("state 0" on the c0 row reads as layer 0's state). Caption each figure with what each box belongs to and what it holds.
   - A command or a config: a code block with a copy button.
   - Full commands, logs, methods and raw data: a collapsed `<details>`.
3. **Lay out the page.**
   - At 1920 × 1080, the first screen holds the controls, the answer and its status.
   - Order the sections: the answer, its conditions, the evidence, the method.
   - Use one 4 px grid. Keep prose to 72 characters per line.
4. **Cut:**
   - decoration: gradients, glows, shadows, emoji, and icons that repeat their label (keep depth that shows a state, such as a pressed key);
   - sentences where a labeled value would do, and text that repeats the data or a label;
   - rows that add height but no information, internal settings, sales words and placeholder text;
   - digits that the measurement does not support, controls that do nothing, and colors without a meaning.
5. **Build** with the host's stack. With no host, build one HTML file with inline CSS and JS. Put the data in one object, and make every view from it. Use inline SVG for small charts. Label sample data once, near the top. Build only what shows: a hidden view and a closed menu, dialog or tooltip have no elements. Prefetch the data of what the reader may open next, never its DOM.
6. **Check in a browser, and look at every screenshot.**
   - At 1920, 1440, 1024 and 390 px wide: no horizontal scroll, clipped text or overlap.
   - Open each state, from its URL where it has one: default, hover, focus, empty, error, loading and each data state.
   - Click every control, and read the result back from the page. Do one pass with the keyboard only.
   - The console has no errors or warnings, and no request fails.
   - Read every string on the page. Delete each one that is not a label, a value, a state or the user's own content.
   - Contrast is at least 4.5:1 for text and 3:1 for lines and control borders.
   - Put the page next to the host at the same width. Fix each difference that the host does not explain.
7. **Show** the screenshots and the address before you publish.

## Show, don't tell

- The page shows each fact as structure, position, size, color or a value. The words on it are labels, values and states.
- Draw each relation: an order is a chain with arrows, a part is indented under its whole, "this fixes that" is a link between the two, the current item is highlighted in its list.
- Delete every sentence that explains the page, says how to use it ("Pick a version to see what changed"), describes what the reader sees ("The diff shows this PR's own entries only"), gives a reason that the layout already shows, or sums up data that the page shows ("36 MRs go into 19 PRs, 7 form 3 stacks").
- A tool page has no help text, captions, summary paragraphs, empty-state advice or tooltips that repeat a label. A state is a word or an icon ("1 version", a check mark), not a sentence.
- Before you add a word, find the shape that shows it. Use a label only when no shape can.

## Look

- Use one theme on a page: the host's. Only the one thing that the reader came for, such as a command, can stay dark on a light page.
- Use one accent color, exactly the brand color if there is one, only for the primary action, the selection and links.
- Use two font weights and at most four text sizes. Make hierarchy with size and weight, not with color.
- Use a monospace font for code and identifiers, and tabular figures for numbers in a column.
- Use one component for each kind of control and one corner radius for each kind of shape, from the host's tokens. Nested shapes have concentric corners. A control that switches something important, such as a command, has nearly square corners; a small tag is a pill.
- Match a new part's polish to the parts around it.
- A selected or pressed item is solid, at least the size of the others, and stands out from its background at a glance. Keep its depth subtle.

## Stability

- Nothing moves unless it has to. A change in one part moves nothing outside it, not even by a pixel. A control keeps the size of its largest state. Items in a row align at the top.
- Check this with the boxes' exact positions (`getBoundingClientRect`) before and after each change, not by eye: rounding can shift a box by one pixel.

## Text that does not fit

- Never truncate a fact that the reader needs; wrap it.
- Group similar names and show their shared parts once (`run_{a,b}_v2`); show each full name on hover. A line too long for its box fades out at its end.
- A field shows a value's readable form at rest, and its raw text while it is edited.

## Numbers and tables

- Give each number its unit, in its label or its column header. Right-align numbers and left-align text.
- Name each row and column dimension by its exact meaning in the system ("worker threads per host", not "threads"), so that no reader takes it for something else.
- Use thousands separators, and the same decimals in a column. Give measured values their spread and count.
- Show a change as before → after, with the result in bold.
- Put the conditions that differ between numbers next to each number, and the shared environment in a box of its own.
- All the numbers in one panel come from one measurement. Compute each summary sentence from the data.
- Sort a table by the column that answers the question, and make bold only the answer.

## Charts

- Label each axis with its metric and unit. Use round tick values. Axes of amounts start at zero.
- With four series or fewer, label the lines, not a legend.
- Show the exact values on hover. Do not use 3D or two y-axes.

## Commands

- The copy button copies exactly the command on the screen, and confirms with a word. Draw labels with CSS, so that a selection copies only the command.
- Put environment variables first, then one flag on each line. Pin the version: an image digest or a commit.
- A command to copy has no path, hostname or other detail of the machine that ran it. Next to the command, say what was left out.

## Status

- Give each record one status, with a word and a status color, its evidence and its date. Status colors mean status only.
- Do not show a number, a chart or a panel that no data supports. Say what is absent and why.
- A blocked choice shows the rule that blocks it and one way out. Never fall back to another choice silently.

## Controls and links

- Use native elements with a visible focus ring. Give each hover effect to keyboard focus too.
- Link every external thing that has a page, such as the release, the commit or the source run, even a page on an internal network.
- Keep the selection in the URL, as readable names (`view=latency`), not indices. One function reads and writes the address.
- An invalid URL opens the closest valid view, under a red banner that lists each bad part.

## PRs and docs

- Say first what the change does. Then give the result as before and after in a Markdown table, with the setup under it.
- Use a screenshot only to prove what text cannot.
- Link code at a pinned commit and line range.

# Loop

**Read the medium** before the first change. Find what limits the work and the reader: the screen sizes and themes it is used at, the pixel grid of an icon, the character cell of text art (often twice as tall as wide), the palette, the export format. Work that ignores them looks wrong, and the user often can't say why.

## Peek at every visible change

If you cannot take screenshots (no browser, or no permission to install one), say so at the top of your message. Ask the user for a way to look: permission to install a headless browser, or their screenshot. Visual work that no one looked at is not done.

1. **Start the peek as soon as you make the change,** in the background (a background shell job, or a subagent for anything that takes more than a few screenshots), and keep working with the user while it runs. Never wait for the user to look first.
2. **Take the screenshots that show what the user will see,** with a headless browser and a time limit (`timeout 40 chrome --headless --screenshot=... --window-size=W,H URL`):
   - at real size, at 1x and 2x pixel density, at the user's window size and at a phone's;
   - in every place it is shown: on its own page, and embedded where it is used (a tile on another site, an iframe, a panel);
   - in every state the change touches, including each control's extremes, one at a time and all together;
   - for an animation, a few frames at different points of its cycle.

   Look at real size first. Crop and enlarge only to examine what you saw there. What is clean when enlarged can be a blur, stripes or moiré at its real size.
3. **Critique the pixels, not numbers.** A count of frames that change, a pixel diff, a passing test or a matching hash says that something moves or loads, not that it looks right. For each screenshot, ask: does it look like what it is meant to be at this size? Is anything clipped, blurred, jagged, striped, faint, misaligned, overlapping or broken? Would the user see a problem?
4. **Fix each problem you would not show the user,** and every other instance of the same kind, then peek again at what the fix touches. A fix to one state can break another; look at the others too.
5. **Tell the user** in one line what the peek found and what you fixed, or that it found nothing, with the sizes and places you looked at. Never say that something looks right unless you peeked at it.

## Iterate in rounds

When the user chooses between versions, also do these steps.

1. **Keep one view that reloads by itself.**
   - If the work has its own dev server with live reload (a web app, a docs site, a slide tool), use it.
   - Otherwise, serve a scratch folder with `live-server --port=8001 --no-browser --quiet <folder>` in the background, and write the view to `index.html` there. End it with `</body>`: live-server adds its reload script there. Inside that page, show what is not HTML: an image as `<img>`, a PDF or a slide as `<iframe>` or `<embed>`, a chart as its own output.
   - If the port is taken by your own earlier server, stop that one first.
   - Give the user the address once. After that, never give a new link: write each round over the same view.
2. **Build the round.**
   - Show each version where and how it is used: a page at the user's window size and at a phone's; a component in each state; an icon in a browser tab on a dark and a light bar at 1x and 2x; a logo at every size it is shown at; a chart with real data. Add a close-up of the part that changed.
   - When there is more than one version, put the current one first, so the user compares against it, and label each with what is different, in a few words.
   - Make versions that differ in one idea each. When the user can't say what is wrong, make a few that differ a lot.
   - Keep the scripts that make the versions in the scratch folder, so the next round changes one number, not the whole thing.
3. **Peek at every version before the user does,** and judge each as the user will see it, not in the close-up. Fix or remove each version you would reject. Do not show a round you would not pick from. Check the view itself: everything loads, the close-ups show the right part, the console has no errors.
4. **Tell the user** only "Look at the tab again", and at most one line: your pick and why, or what you could not fix. Do not describe each version; the labels do that.
5. **When the user picks,** put the version into the project, peek at it where it is really used (the site, the app, the browser tab, the exported file), and stop your server when the work is done.
