---
name: unfold
description: Explains a code change flow by flow so its owner can change it themselves. Use when the user asks what you changed and why, how a change works, what it could break, or to explain a commit.
argument-hint: "[commit or range]"
license: MIT
---

# Unfold

Explain a finished change to the person who owns the code. They have not read the diff. Afterwards they can answer three questions without you: **where does it start, what could it break, and where would I change it?**

The change is the one just made in this chat, or `$ARGUMENTS` when a commit or range is given. The explanation is your reply. The project stays exactly as it was: everything you run happens in a new folder from `mktemp -d`, which you remove at the end.

## Steps

`unfold.py` is in `scripts/` beside this file. Run it with `python3` from the folder the session started in, since file links are relative to it.

### 1. List the change

`python3 <skill folder>/scripts/unfold.py changes [commit or range]`

It lists every file, new ones included, and the commit that holds the code before. For uncommitted work, the list can hold files from before this chat: name them as unrelated in one line.

Done when you know the part each listed file plays.

### 2. Trace the flows

A **flow** is one path from what starts it (a click, a request, a schedule, a command) to where it ends (a screen, a response, a saved row). Read the diff, then the whole of each changed function, then follow the calls in both directions. Use the language server when there is one, because text search confuses equal names. Between a browser and an API, match the path that is called with the route that serves it.

For a bug, find the exact line that caused it, and say why the change removes the cause.

Done when every changed function sits in a flow, and you have opened every place that calls it.

### 3. Get evidence

Every claim carries its evidence:

- **ran**: you executed it for this explanation, or earlier in this chat after the last edit
- **read**: it is in the code
- **guess**: your opinion, or a reason nobody wrote down

Running beats reading. Claims about behaviour that come only from reading are often wrong, so run what you can. For the code before, take the whole repository, because parts of it depend on each other: `git archive <commit before> | tar -x -C <temporary folder>`. When it needs its dependencies, install the ones that commit names, in that folder.

- **Any change:** the old and the new code on the same real inputs, and the tests that came with the change.
- **A bug:** it happens on the old code and is gone on the new.
- **Logic:** also empty, very long and odd inputs. Look for a result that got **worse**.

Run only what is safe to repeat. Production, real accounts, messages, payments and shared databases are read about, and listed as not checked.

Done when each major claim is *ran*, or you can say why it could not be.

### 4. Write the draft

Read one example for tone, depth and honesty: [a feature](examples/feature.md) or [a small bug fix](examples/bug.md). Their sections are not a form to fill in. A change that is both starts with the part people notice most. Then write the reply into a file in the temporary folder, following the rules below.

### 5. Check it, then send it

`python3 <skill folder>/scripts/unfold.py check [commit or range] < draft.md`

It opens every link, looks for the linked name on that line, and finds changed files you never named. A group of files can be named as a pattern in backticks, such as `tests/**`.

Done when it prints `OK`. Send the draft as your reply, unchanged.

## How to write it

**Order.** The summary, the flows with the most important first, the evidence, what is worth knowing, and where to change it.

**The summary comes first and is enough on its own.** Someone who stops reading there knows what happened and why. It has, in this order:

1. **The whole change in 3 to 6 plain sentences:** what was wrong or missing, what was done about it, how the parts work together, and what is different now. For a bug, the cause is one of them. Function names and code wait until the flows.
2. **Before and after,** as the user of the program notices it, with real inputs.
3. **The parts,** when more than two files changed: each file or group of files with its job in this change, in a few words, the most important first. This is the map for the flows below.

**Length follows importance.** The whole explanation is a five-minute read at most. When it is longer, shorten the improvements first, then the smaller flows.

| Size | When | Length |
|---|---|---|
| Small | Text, styling, a rename, a move | One or two lines |
| Normal | Ordinary logic with few callers | A short paragraph |
| Major | A real decision, complex logic, many callers, or anything about data, sign-in, deletion or money | As long as it needs |

A change that is small as a whole gets a summary of one or two sentences, a few lines after it, and no headings.

**The shape follows the function.** Show what helps with this one:

| Kind | Build it around |
|---|---|
| Logic | What goes in and out, on two or three real examples |
| Endpoint | Request, checks, response, each error |
| Screen | What the user does and sees, also when loading, empty or failing |
| Query, migration | The data before and after, and whether it can be undone |
| Job, event | What starts it, and what happens when it runs twice or stops halfway |
| Call to another service | What is sent, and what happens when it is slow or down |

**One real input** travels the whole flow. Draw a major flow as a small text diagram with that input in it.

**Name a function together with its job:** "`find_coupon()` decides whether a code counts".

**A line that does several things** is taken apart in a table: real values in, the value it gives, what that means.

**A decision between real alternatives** gets a small table: chosen and alternative, good and bad. Say so when the alternative is better. The reasons come from this chat or the commit message. When they were never written down, mark them *guess*.

**Always say** what was *not* checked, and what still does not work.

**Close with "If you change it yourself":** what they may want to do, and the function to open. Include the second place to edit when logic is duplicated.

**When there is something to say,** and only then: changes nobody asked for, related files that were left alone, at most three improvements with what each costs. Suggest them and leave the code as it is.

**Language.** Short sentences in plain words, with the correct technical terms. Link a function or line the first time a section names it: [`total()`](shop/cart.py#L20) or [cart.py:20](shop/cart.py#L20). For an older commit, link to where the code is now. Name a file that is gone without a link, and say so.

End with "N of N files explained", and how many of them are tests.
