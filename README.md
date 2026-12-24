# Petunia's Peculiarium

Companion resource site for the podcast *Petunia's Peculiarium*: true stories from macabre history, beginning in Boston, told by Petunia Pickman.

Live site: https://petuniaspeculiarium.com (GitHub Pages; the old faemayhem.github.io address forwards there)

## Layout

- `index.html`: home page and episode list
- `episodes/_template.html`: copy this to `episodes/epNN.html` for each episode's resource page
- `images/epNN/`: images for each episode (public domain or openly licensed, credited on the page)
- `assets/style.css`: shared styles, with light and dark themes

Plain HTML and CSS, no build step. GitHub Pages serves the `main` branch root.

## Generated pages

`python3 tools/build_pages.py` rebuilds the transcript pages (`transcripts/`), the Transcripts list,
and the episode pages for Ep 3 onward from the data in that script. Transcript text comes from the
Google Doc transcripts, exported as plain text into `tools/transcripts/`.

## Automatic tests

```
npm test
```

Opens every page, walks through the house room by room, and checks that choices and finds are saved, at a phone size and a
desktop size, in a Chrome window you can't see. It takes about six minutes. The first time on a new computer, run `npm install`
and `npx playwright install chromium` (Node 22 or newer). It uses `/usr/bin/google-chrome` if that exists; to use another
Chrome, put its path in `CHROME`.

The tests serve their own copy of the site and answer every outside address themselves, so running them never counts as a visit
and never touches the notice board. Lines marked `TODO` are known bugs that don't fail the run (`docs/bugs-found.md`).

Run it before anything goes to `main`. One file at a time: `node --test tests/finds.test.js`.

## More about the code

- `docs/code-map.md`: what each script does, what it saves in the browser, what depends on what
- `docs/bugs-found.md`: bugs the tests found, and their state
- `docs/rooms-split-plan.md`: how to split `assets/rooms.js` when nobody else is working in it
