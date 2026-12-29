# Unfold

**Understand a code change before you own it.**

Your coding agent has just changed 14 files. The tests pass, and it looks fine. Could you fix it yourself at 2 a.m.?

Unfold is an agent skill that explains a finished change to the person who has to live with it. It follows the change from the click to the result, runs the old and the new code on the same input, and tells you what it found.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.png">
  <img src="assets/hero-light.png" alt="On the left, a diff that adds coupons to a shop, with the line 'shipping = shipping_cost(goods - off)' marked. On the right, two receipts for the same cart: $51.00 with free shipping, and $50.90 with a 10% coupon, because the coupon adds $5.00 for shipping.">
</picture>

## Install

```bash
npx skills add jaganath10486/unfold-diff
```

This installs it for the current project. Add `-g` to have it in all your projects.

<details>
<summary>Other ways to install</summary>

**As a Claude Code plugin.** Type these inside Claude Code:

```
/plugin marketplace add jaganath10486/unfold-diff
/plugin install unfold-diff@unfold-diff
```

The command is then `/unfold-diff:unfold`.

**By hand:**

```bash
git clone https://github.com/jaganath10486/unfold-diff
mkdir -p ~/.claude/skills
ln -s "$PWD/unfold-diff/skills/unfold" ~/.claude/skills/unfold
```

</details>

You need Git and Python 3.9 or newer. There is nothing else to install.

## Use

| Type | It explains |
|---|---|
| `/unfold` | The change your agent just made |
| `/unfold a1b2c3d` | One commit |
| `/unfold main..my-branch` | Everything between two points |

You can also just ask: *"What did you change, and what could it break?"*

The answer appears in the chat. Your project stays as it is.

![A real explanation of the coupon change, scrolled from the summary to the last line.](assets/demo.gif)

*A real reply about the coupon change in the picture above. [Read it in full.](demo/reply.md) For this run, the examples were taken out of the skill and the later fix out of the shop, so there was no answer to copy. Unfold still found the lost free shipping. It also found that a 5% coupon would make this order more expensive.*

## What you get

1. **A summary first.** The whole change in a few plain sentences, then before and after with real inputs. You can stop reading there.
2. **The flow.** One real input, followed from the click or the request to the result. Every function comes with its job and a link to its line.
3. **Proof.** What was run, on the old code and on the new, and what came out.
4. **What was not checked.** Always, so that you know where to look yourself.
5. **Worth knowing.** Surprises, and changes that nobody asked for.
6. **Where to change it.** "To add a coupon, open this. To change the order, open that."

The length follows the importance. A new label gets one line, and a change to payments gets as much as it needs.

Read two complete examples: [a feature](skills/unfold/examples/feature.md) and [a small bug fix](skills/unfold/examples/bug.md). Their code links work inside the [demo shop](#try-it-on-the-demo-shop).

## Why you can trust it more than a summary

A fluent explanation can still be wrong. Unfold does three things about that:

- **It runs the code.** The old version is unpacked into a temporary folder, and both versions get the same inputs.
- **It marks each important claim.** *Ran* means it was executed. *Read* means it is in the code. *Guess* means that nobody wrote the reason down.
- **It checks its own links.** Before you see the reply, a script opens every link, looks for the function on that line, and reports each changed file that the explanation forgot.

```mermaid
flowchart LR
    A["List every<br>changed file"] --> B["Follow the flow<br>from click to result"]
    B --> C["Run the old code"]
    B --> D["Run the new code"]
    C --> E["Write the<br>explanation"]
    D --> E
    E --> F{"Links right?<br>All files named?"}
    F -- no --> E
    F -- yes --> G["Reply"]
```

It is still an AI model writing the text. The script proves that a link points to the right line. It can't prove that the sentence around it is right.

## Try it on the demo shop

The demo is a tiny shop with two commits to explain. One of them hides the surprise in the picture above.

```bash
git clone https://github.com/jaganath10486/unfold-diff
./unfold-diff/demo/make.sh tiny-shop
cd tiny-shop
claude
```

Then type `/unfold HEAD~1` for the coupons, or `/unfold HEAD` for the bug fix that came after. The skill's two examples explain these same commits, so expect a similar answer. The fairer test is a commit of your own.

## Good to know

- **It runs your code.** The skill tells the agent to work in a temporary folder, to run only what is safe to repeat, and to leave production, payments, messages and shared databases alone. These are instructions, not a sandbox, so keep your agent's permission prompts on.
- **It has no server and collects nothing.** Your agent reads the change the same way it reads the rest of your code.
- **It takes time and tokens,** because it runs things. The small demo change took just under two minutes. For a one-line change, the diff is faster.
- **Tested with Claude Code on macOS.** The skill follows the open [Agent Skills](https://agentskills.io) format, so other agents can load it, but none of them has been tried. The script is also tested on Linux. Windows is untested.

## Update or remove

| Installed with | Update | Remove |
|---|---|---|
| `npx skills` | `npx skills update unfold` | `npx skills remove unfold` |
| Plugin | `claude plugin marketplace update unfold-diff`<br>`claude plugin update unfold-diff@unfold-diff` | `claude plugin uninstall unfold-diff@unfold-diff` |
| By hand | `git pull` | Delete the link |

## Something similar

[explain-diff-html](https://github.com/malav2110/explain-diff-html) turns a change into a web page with a quiz at the end. Choose it to study a change or to share one. Choose Unfold for an answer in the chat, with the old and new code run side by side.

## Contributing

Did an explanation miss something or get something wrong? [Open an issue](https://github.com/jaganath10486/unfold-diff/issues) and say what the change was. That helps the most. To change the skill itself, see [CONTRIBUTING.md](CONTRIBUTING.md).

[MIT licence](LICENSE)
