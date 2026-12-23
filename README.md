# Reverse Engineer Reel

A free Claude skill. Give Claude any reel you love, and it breaks the video down frame by frame: the cuts, the captions, the motion, the camera moves and the sound. It writes up the patterns that make it work, then helps you rebuild that style with your own story.

Works for motion graphics, talking-head videos and AI videos.

## Download

**[Download reverse-engineer-reel.skill](https://github.com/Hammad4-art/reverse-engineer-reel/releases/latest/download/reverse-engineer-reel.skill)**

## Install

**Claude app (claude.ai or desktop):** open Customize → Skills (called Plugins in newer versions) and upload the file you downloaded. [Claude's guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude) shows each click. There is also a [.zip version](https://github.com/Hammad4-art/reverse-engineer-reel/releases/latest/download/reverse-engineer-reel.zip).

**Claude Code:**

```bash
git clone https://github.com/Hammad4-art/reverse-engineer-reel ~/.claude/skills/reverse-engineer-reel
```

You also need `ffmpeg` and Python 3 with `numpy` on your computer. To render motion graphics, you need Node.js and Google Chrome too (run `npm i puppeteer-core` in the render kit folder).

## Use

Tell Claude:

> Reverse engineer this reel: [link to the reel]. Then help me make my own version about [your story].

If Claude can't open the link, save or screen-record the reel and give it the file.

Want AI video in your version? Connect [Higgsfield](https://higgsfield.ai/mcp), [ImagineArt](https://www.imagine.art/mcp) or any video model you like. The skill tells you what each clip costs in credits and waits for your OK.

## What you get

- Every cut, with its time and the length of each shot
- Contact sheets of the whole video, plus a close look at the first 3 seconds
- Caption style, timing and motion
- A sound map: tempo, beat grid, drops and sound effects
- A written teardown of the patterns that repeat
- A plan, or a working render kit, to build your own version

It won't be one prompt. Expect a few rounds of your own taste and feedback, and that is what makes it yours.

## Credit the creator

Please credit the original creator when you post your version. The skill rebuilds the system behind a reel, not someone's content or music.

## Made by

Hammad Mahmood, product designer. [studiohammad.com](https://studiohammad.com) · [Instagram](https://www.instagram.com/hammad.dezign/) · [LinkedIn](https://www.linkedin.com/in/hammad-mahmood/)

MIT licence. Use it, change it, share it.
