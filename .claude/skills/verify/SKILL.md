---
name: verify
description: Prove a change in this repo works by building one tiny made-up video with the real scripts and comparing the result with main, after the tests pass and before calling it done. Use for a changed script or checker in skills/brag, a template, the launch site or skill text, and when asked to verify, prove or double-check a change here. It checks the tools. To check a finished video, use the brag skill's own verifier.
---

# Verify a change in this repo

The `brag` skill already ships a checker for a finished video, `skills/brag/scripts/verify.py`. `brag-slim` has no script, only an instruction to look at stills. This page checks the tools themselves, that checker included. It runs the checker and does not repeat what it does.

## 1. Say what would prove it

One line before running anything: "This works if X happens, and is broken if Y happens." If no output could show Y, pick a different check.

## 2. Set up two copies and no keys

Run this in bash from your worktree. One copy is main, the other is your change.

```bash
S=$(mktemp -d); mkdir -p "$S/main" "$S/mine" "$S/home"
git fetch -q origin main
git archive origin/main skills/brag | tar -x -C "$S/main"
git ls-files -co --exclude-standard skills/brag | tar -c -T - | tar -x -C "$S/mine"
nokeys() { env -i PATH="$PATH" HOME="$S/home" PYTHONDONTWRITEBYTECODE=1 "$@"; }
```

Put `nokeys` before every run. The paid scripts look for a key in the environment or the home folder, so they stop there. It is a safety net. It does not make the list at the end safe to run.

## 3. Build one small video with your copy

Twelve seconds, ten frames a second, a test pattern and invented text. It needs `ffmpeg` and `python3` with `numpy`, and no browser. This step and the next one took four minutes together on a busy Mac.

```bash
K="$S/mine/skills/brag/scripts"; P="$S/good"; mkdir "$S/frames"
nokeys bash "$K/scaffold.sh" "$P" "Sock Finder" concept
cat > "$P/SCRIPT.md" <<'EOF'
## On-screen text

- Label: "Concept preview" [src: X-0]
- Line: "Socks that find their pair" [src: X-1]
EOF
nokeys python3 - "$P" <<'EOF'
import json, pathlib, re, sys
p = pathlib.Path(sys.argv[1])
def swap(name, pattern, new):
    text, n = re.subn(pattern, new, (p / name).read_text(), flags=re.S)
    assert n == 1, f"{name}: the template changed, fix this step"
    (p / name).write_text(text)
swap("BRIEF.md", r"Duration target: \d+", "Duration target: 12")
swap("index.html", r"const\s+SCENES\s*=\s*\[.*?\]\s*;",
     "const SCENES = [{id:'s1', start: 0, end: 4.2},{id:'s2', start: 4, end: 8.2},{id:'s3', start: 8, end: 12}];")
plan = json.loads((p / "audio-plan.json").read_text())
plan["total"], plan["ring"]["at"] = 12.0, 9.0
for part in ("bed", "foley"):
    plan[part] = [x for x in plan[part] if x["at"] < 11]
(p / "audio-plan.json").write_text(json.dumps(plan))
EOF
ffmpeg -v error -f lavfi -i "testsrc2=s=1920x1080:d=12:r=10,fade=in:d=2" "$S/frames/%05d.png"
nokeys python3 "$K/audio.py" "$P/audio-plan.json"
nokeys bash "$K/mux.sh" "$S/frames" "$P/soundtrack.wav" "$P/renders/v.mp4" 6 10
nokeys python3 "$K/verify.py" "$P/renders/v.mp4" --project "$P"; echo "exit $?"
```

Good is `exit 0`, no FAIL, and PASS on file, loudness, pace, poster, copy, sources and concept. The WARN rows are about study files this made-up project does not have. The pattern starts black on purpose, so a poster that did not reach the first frame shows. Open `$P/renders/v.mp4` and look at it.

## 4. Try to break it

Each case breaks one thing, then both checkers judge the same files.

```bash
try() {  # try <name> <command that breaks it>
  cp -R "$S/good" "$S/$1"; ( cd "$S/$1" && eval "$2" )
  for side in main mine; do
    nokeys python3 "$S/$side/skills/brag/scripts/verify.py" "$S/$1/renders/v.mp4" --project "$S/$1" > "$S/$1.$side"
    echo "$1 | $side | exit $? | $(grep -E '^[a-z]+ +FAIL' "$S/$1.$side" | cut -c1-110)"
  done
}
volume() { ffmpeg -v error -y -i renders/v.mp4 -c:v copy -af "$1" -c:a aac -ar 48000 t.mp4 && mv t.mp4 renders/v.mp4; }
try nothing    true
try too-loud   'volume "volume=14dB,alimiter=limit=0.6:level=0"'
try too-quiet  'volume "volume=-8dB"'
try no-sound   'ffmpeg -v error -y -i renders/v.mp4 -c copy -an t.mp4 && mv t.mp4 renders/v.mp4'
try scene-gap  'sed -i.bak "s/start: 8,/start: 9.5,/" index.html'
try poster     'ffmpeg -v error -y -f lavfi -i color=black:s=1920x1080 -frames:v 1 renders/v-poster.jpg'
try dash       'printf "\n- Line: \"Socks \342\200\224 found\" [src: X-2]\n" >> SCRIPT.md'
try no-source  'printf "\n- Line: \"Never lose one\"\n" >> SCRIPT.md'
try no-label   'sed -i.bak "s/id=\"concept-label\"/id=\"x\"/" index.html'
```

`nothing` has to end with exit 0. Every other case has to end with exit 1 and name the row it broke. `main` and `mine` may differ only where you meant them to. Then do both of these:

- Add one case with the exact bad input your change is about, and one with the nearest good input.
- Check the receipt: `verify.py <video> --check-receipt` says OK for the good video, refuses the one in `$S/too-loud`, and refuses a good one whose file changed afterwards.

## 5. Changes the small video does not reach

- **`skills/brag/scripts/compare.py`:** the same video twice ends with exit 0. A still video as the second one ends with exit 2.
- **`skills/brag/scripts/voice.py`:** `--dry-run` only. Try it with and without an approved line in BRIEF.md, and read the last line it prints.
- **`skills/brag/scripts/render_frames.py`, or a page template:** scaffold a fresh project, because the page from step 3 is only for the checker. In it, run `uv run --with playwright python "$K/render_frames.py" --page index.html --stills 1,6 --out a`, then again with `--out b`. Look at the stills. `shasum a/* b/*` has to give the same sum for the same second.
- **The site in `docs/`:** `node scripts/check-docs.mjs`, then serve the folder with `python3 -m http.server` and look at it, once at phone width. The script checks that files exist. It does not check how the page looks.
- **The text of `brag-slim`:** `cmp skills/brag-slim/SKILL.md skills/brag-upstream/slim.md`. The two have to stay the same.
- **Any skill text:** confirm the copy that loads is the copy you edited. `ls -l ~/.claude/skills/` shows where an installed skill really lives. It is not your worktree.

## 6. What counts as proof

- The commands, the exit codes, and the table from step 4. Copy them from the output.
- For each line where `main` and `mine` differ, which one is right and why.
- What was not checked. A test pattern says nothing about taste, and nothing about the page renderer.
- "The tests pass" is not proof. No test here runs the checker on a video that should pass, and this repo has no checks on GitHub that run code.

If a bad case got through, the change is not done. Fix it and add that input to the tests.

## Never run these as a check

- **Costs money:** `skills/brag/scripts/gen_image.py` buys an image on every run and has no dry run. `skills/brag/scripts/voice.py` without `--dry-run`. Any Apify actor, video or image model, from a script or from a session tool.
- **Runs long:** a full render, meaning `skills/brag/scripts/render_pipe.py`, `skills/brag/scripts/render_frames.py` with `--total`, or a Hyperframes render.
- **Downloads code:** `skills/brag/scripts/vendor_three.sh`, and the one test that calls it. Skip it with `-k "not page3d"`.
- **Publishes:** turning on GitHub Pages, posting or uploading a video, sending share copy.
- **Reaches the parent repo:** this is a fork. `gh` can pick the parent, so name this repo with `-R` on every call. Never push, comment or open a pull request there.
- **Changes the installed skill:** copying anything into `~/.claude/skills/`.
- **Uses real material:** no client name, no real screen and no real recording as test input. This repo is public.

## Clean up

Leave the scratch folder for the system to clear. `git status --short` shows nothing you did not mean to change.
