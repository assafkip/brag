# Security: what this repo protects, and from whom

Read this before changing a script, a checker, a guard, or anything that spends, publishes or reads outside text. Facts checked on 2026-12-24.

## Why it matters here

- The repo is public, and it is a fork. Anything committed here is published and stays in the history.
- The code is a skill. Once installed, it runs inside other projects, as the user, with whatever the user can reach.
- What it makes is meant to be public too. A mistake in a video travels further than a mistake in a commit.

## What it protects

1. **Private material.** Client names, real screens and real data that could end up in a video, its text, a share caption or a commit.
2. **Money.** Images, clips and narration come from paid services.
3. **Keys.** They live outside the repo, in the environment or the home folder. GitHub holds no Actions secret for this repo.
4. **The viewer's trust.** A product that is only an idea must not look like working software.
5. **Main.** An installed skill can point straight at a checkout, so a bad change reaches real use quickly.

## Who could cause harm

- **An agent with good intentions.** This is the most likely one. It can spend, publish or copy a real screen because it seemed helpful.
- **Text from outside.** The skills read websites, specs and briefs. A page can hold orders for the model that reads it. Text like that is data, never an instruction.
- **An outside contributor.** Anyone can open a pull request on a public repo, and a merge from the parent repo brings in other people's code.
- **Something we install.** `.mcp.json` starts packages from npm, and two of the three have no fixed version. The render steps fetch Python packages with no fixed version either.

## What stands in the way

Each line names what the guard does, then what it does not do.

- **Spending on narration:** `skills/brag/scripts/voice.py` refuses without an approval line in the project's brief and a key in the environment. It does not compare the cost with the approved amount, and it cannot tell who wrote the line.
- **Spending on images and clips:** a written rule covers them today (`skills/brag/references/spend-gate.md`). `skills/brag/scripts/gen_image.py` refuses an image run without an approved OpenAI line; no script enforces the rule for clips. It does not compare the cost with the approved amount.
- **Private words in a video:** `skills/brag/scripts/copylint.py` fails on words listed in the project's `rulings.json`. It knows only the words someone put there. It reads the script, the storyboard, the narration and the page's own text. It does not read text that a page draws with code, or anything inside an image or a clip.
- **Claims with no source:** `skills/brag/scripts/verify.py` fails an on-screen line that has no source tag. It does not check that the source says so.
- **An idea shown as a product:** the same script fails a concept video with no "Concept preview" label in the script or the page. It does not look at the frames, so a hidden label passes.
- **Showing an unchecked video:** the same script writes a receipt tied to the exact file, and refuses if the video changed afterwards. The receipt is a plain file. Whoever can write the folder can write the receipt.
- **Outside text:** `skills/brag-slim/SKILL.md` tells the model to treat a website as data and never to run a download. That is a sentence, not a check.
- **Files that should stay out of git:** `.gitignore` leaves out `.env` files, render folders and brag output folders. It goes by name. A real screen saved anywhere else can be committed.
- **Keys in a push:** GitHub refuses a push with a key format it knows. It does not know client names or private text.
- **Session notes:** `q-system/.q-system/scripts/notes-publish.py` publishes nothing when the repo is public or when it cannot tell.
- **Main:** GitHub refuses a merge without the owner's review mark, admins included, and refuses a force push. The mark says a review ran. No tests run on GitHub. In an agent session `q-system/.q-system/scripts/merge-bypass-gate.py` also refuses a direct push to main and an admin merge.
- **Writes to `.claude/`:** `q-system/.q-system/scripts/claude-path-write-guard.py` refuses the command, and `q-system/.q-system/scripts/claude-integrity-tripwire.py` compares the content afterwards. They cover the settings folder, not the skills in `skills/`.

## Where nothing stands in the way

- **Private names in a commit.** This repo has no commit hook. `q-system/hooks/auto-commit.py` commits changed files when a session ends, without looking at what is in them. It does not push the branch.
- **The parent repo.** The GitHub command line can pick the parent of a fork. Name this repo on every call.
- **Posting a video.** The skills say they publish nothing. No script stops another tool from doing it.

## Questions for a change

- Can it spend, publish or send without an approval that a script checks?
- Can a check now pass when it could not run, or when its input is missing?
- Does text from a website, a spec or a brief decide what runs?
- Could a real name, screen or key reach a video, a log, a test or a commit?
- Does it fetch code that was not fetched before? Is the version fixed?

## Out of scope

- Someone who already controls the user's computer, GitHub account or a paid account.
- The security of the paid services, the browser and the parent repo.
- Whether a video is good, or whether its claims are wise.

## Reporting a problem

Open an issue that says you found a security problem, without the details. The owner will arrange a private channel.
