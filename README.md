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
