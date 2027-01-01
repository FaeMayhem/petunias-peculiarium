#!/usr/bin/env python3
"""Builds the Peculiarium site pages that are generated from data:

- transcript pages (transcripts/*.html) from the plain-text exports in tools/transcripts/
- the Transcripts list (transcripts.html)
- full episode pages for the episodes listed in NEW_EPISODES

Run from the repo root:  python3 tools/build_pages.py
Hand-written episode pages (Ep 1, Footnotes, Spider Diary, Ep 2) are left alone.
To add an episode: export its transcript as text into tools/transcripts/,
add it to TRANSCRIPTS, and add its page data to NEW_EPISODES.
"""
import html
import os
import re

CSS_VERSION = "116"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Courier+Prime&family=IM+Fell+English:ital@0;1'
         '&family=IM+Fell+English+SC&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400'
         '&display=swap" rel="stylesheet">')
MAIL = "petunia@petuniaspeculiarium.com"
E = html.escape


def head(title, desc, up):
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{E(title)}</title>
  <script>if (/[?&]embed=1/.test(location.search)) document.documentElement.classList.add("embed");</script>
  <meta name="description" content="{E(desc)}">
  <meta name="theme-color" content="#111614">
  <meta property="og:title" content="{E(title)}">
  <meta property="og:description" content="{E(desc)}">
  <meta property="og:image" content="https://petuniaspeculiarium.com/assets/img/show-art-1200.jpg">
  <link rel="icon" type="image/png" href="{up}assets/img/favicon.png">
  <link rel="apple-touch-icon" href="{up}assets/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  {FONTS}
  <link rel="stylesheet" href="{up}assets/style.css?v={CSS_VERSION}">
  <script src="{up}assets/keep.js?v=3"></script>
  <script src="{up}assets/access.js?v=7"></script>
</head>
<body>
"""


def nav(up, here=""):
    def item(href, label, key):
        cur = ' aria-current="page"' if key == here else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return ('  <nav class="site-nav" aria-label="Site">'
            + item(up or "./", "&#8962; Home", "episodes")
            + item(f"{up}petunia.html", "Meet Petunia", "petunia")
            + item(f"{up}transcripts.html", "Transcripts", "transcripts")
            + item(f"{up}noticeboard.html", "Notice Board", "board")
            + item(f"{up}extras.html", "Extras", "extras")
            + item(f"mailto:{MAIL}", "Write to Petunia", "mail")
            + "</nav>\n")


def header(up, kicker, title, tagline):
    return f"""  <header class="site">
    <div class="wrap">
      <span class="corners"></span>
      <a href="{up or './'}"><img class="medallion small" src="{up}assets/img/jar-medallion.png" alt="Petunia's Peculiarium home" width="370" height="437"></a>
      <p class="kicker">{kicker}</p>
      <h1>{title}</h1>
      <p class="tagline plain">{tagline}</p>
    </div>
  </header>
"""


def footer(up):
    return f"""  <footer class="site">
    <div class="wrap">
      <p><a href="{up or './'}">All episodes</a> · Petunia's Peculiarium is written and performed by Marie Alessandro. Petunia Pickman is a character created by Marie Alessandro.</p>
      <p>Write to Petunia: <a href="mailto:{MAIL}">{MAIL}</a></p>
    </div>
  </footer>
  <script src="{up}assets/cabinet.js?v=12" defer></script>
  <script src="{up}assets/curios.js?v=67" defer></script>
  <script src="{up}assets/wonders.js?v=23" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- transcripts

TRANSCRIPTS = [
    # (text file, page slug, display title, label, episode page, spotify id)
    ("ep01.txt", "ep01-forty-feet-down", "Forty Feet Down From Forever", "Episode 1",
     "episodes/ep01-forty-feet-down.html", "7bC6HznMn5VA8LCRyGICCZ"),
    ("ep01fn.txt", "ep01-footnotes-pickwick", "Footnotes: The Pickwick Club", "Episode 1 Footnotes",
     "episodes/ep01-footnotes-pickwick.html", "2uhnKZG4rZEW8IVbMVgzVX"),
    ("spider.txt", "bonus-spider-diary", "The Spider Diary of John Quincy Adams", "Bonus",
     "episodes/bonus-spider-diary.html", "4SubniQyx1roM9YhWF8esh"),
    ("ep02.txt", "ep02-lady-in-black", "The Lady in Black", "Episode 2",
     "episodes/ep02-lady-in-black.html", "4BzCZl1ynhln3G3rdPc6S2"),
    ("ep03.txt", "ep03-ether-dome", "Welcome to the Ether Dome", "Episode 3",
     "episodes/ep03-ether-dome.html", "1LIvuc7Ao5WZkWPs2lvqbA"),
    ("ep04.txt", "ep04-turkey-for-mr-littlefield", "A Turkey for Mr. Littlefield", "Episode 4",
     "episodes/ep04-turkey-for-mr-littlefield.html", "4rNZ58xMLPW69aYAWz4ha2"),
    ("padi.txt", "bonus-padihershef", "Padihershef, the Mummy of the Ether Dome", "Bonus",
     "episodes/bonus-padihershef.html", "0liGEsS58scAmuc09cfaEM"),
    ("ep05.txt", "ep05-worth-his-weight-in-dimes", "Worth His Weight in Dimes", "Episode 5",
     "episodes/ep05-worth-his-weight-in-dimes.html", "3oNqITQ03BxLQNaYP7NaDj"),
    ("ep06.txt", "ep06-boon-appetit", "Boon Appétit", "Episode 6",
     "episodes/ep06-boon-appetit.html", "1fet7oP2iwjuxGEWfpxsG2"),
    ("ep07.txt", "ep07-a-long-winters-nap", "A Long Winter's Nap", "Episode 7",
     "episodes/ep07-a-long-winters-nap.html", "6cUBqzifhmZUbzPgkpKoQg"),
    ("ep08.txt", "ep08-the-telephone-in-the-tomb", "The Telephone in the Tomb", "Episode 8",
     "episodes/ep08-the-telephone-in-the-tomb.html", "35gkl2gUYiZS3vFkjMzyAo"),
]

SPEAKER = re.compile(r"^([A-Z][A-Z .'\-]{1,40}):\s*(.*)$")


def transcript_body(path):
    raw = open(path, encoding="utf-8-sig").read().replace("\r", "")
    lines = [l.strip() for l in raw.split("\n") if l.strip()]
    # first three lines are the doc's own title block
    lines = lines[3:]
    out, last = [], None
    for l in lines:
        if l.startswith("[") and l.endswith("]"):
            out.append(f'      <p class="sfx">{E(l)}</p>')
            continue
        m = SPEAKER.match(l)
        if m:
            who, text = m.group(1).title(), m.group(2)
            cls = "who-" + re.sub(r"[^a-z]", "", who.lower())
            show = who != last
            last = who
            label = f'<span class="who {cls}">{E(who)}</span> ' if show else ""
            out.append(f'      <p class="line {cls}">{label}{E(text)}</p>')
        else:
            cls = "who-" + re.sub(r"[^a-z]", "", (last or "").lower()) if last else ""
            out.append(f'      <p class="line {cls}">{E(l)}</p>')
    return "\n".join(out)


def build_transcripts():
    os.makedirs(os.path.join(ROOT, "transcripts"), exist_ok=True)
    for fn, slug, title, label, ep_page, sid in TRANSCRIPTS:
        body = transcript_body(os.path.join(ROOT, "tools", "transcripts", fn))
        up = "../"
        page = (head(f"{title}: transcript | Petunia's Peculiarium",
                     f"Full transcript of {label}, {title}, from Petunia's Peculiarium.", up)
                + header(up, f"{label} · Transcript", E(title),
                         "Every word of the episode, with sounds and music described in square brackets.")
                + nav(up, "transcripts")
                + f"""  <main class="wrap transcript">
    <div class="listen">
      <p><a href="{up}{ep_page}">&larr; Episode page: images and sources</a> · <a href="https://open.spotify.com/episode/{sid}">Listen on Spotify</a></p>
    </div>
    <article class="script">
{body}
    </article>
  </main>
"""
                + footer(up))
        open(os.path.join(ROOT, "transcripts", f"{slug}.html"), "w").write(page)

    items = "\n".join(
        f'      <li><span class="title"><a href="transcripts/{slug}.html">{E(title)}</a></span>'
        f'<span class="meta">{E(label)} · <a href="{ep_page}">episode page</a></span></li>'
        for fn, slug, title, label, ep_page, sid in reversed(TRANSCRIPTS))
    page = (head("Transcripts | Petunia's Peculiarium",
                 "Full transcripts of every episode of Petunia's Peculiarium.", "")
            + header("", "Petunia's Peculiarium", "Transcripts",
                     "Every episode in full text, for reading along, searching, or listening another way.")
            + nav("", "transcripts")
            + f"""  <main class="wrap">
    <p>Each transcript follows the episode as recorded, with speakers named and sounds and music described in square brackets.</p>
    <ol class="tx-list">
{items}
    </ol>
  </main>
"""
            + footer(""))
    open(os.path.join(ROOT, "transcripts.html"), "w").write(page)


# --------------------------------------------------------------- new episodes

NEW_EPISODES = {
    "ep03-ether-dome": dict(
        kicker='Season 1, Episode 3 · <span class="tag">Medical history</span>',
        title="Welcome to the Ether Dome",
        tagline="16 October 1846, Massachusetts General Hospital, Boston",
        desc="Sources, images and transcript for Episode 3: the first public ether surgery and the three men who claimed it.",
        spotify="1LIvuc7Ao5WZkWPs2lvqbA", transcript="ep03-ether-dome",
        house="Mr. Morton’s glass inhaler sits on a shelf in Petunia’s map room.",
        chapters=[("0:00", "The inhaler"), ("2:48", "The Ether Dome"), ("3:46", "Morton's secret ingredient"),
                  ("4:23", "Jackson against Morton"), ("4:50", "Ether frolics"), ("5:35", "Jackson's end"),
                  ("6:09", "Morton's end"), ("6:59", "Horace Wells"), ("10:29", "What didn't fit in the story"),
                  ("13:52", "The patient, the word, and the monument"), ("17:38", "Goodnight"),
                  ("19:16", "From the archive: “Hard Times, Come Again No More”"), ("21:37", "Credits")],
        story=["October 1846 at Massachusetts General Hospital, when a dentist named William Morton held a glass globe of ether to a patient's mouth, Dr. Warren cut into him, and the man did not scream. Morton's secret “Letheon” and the orange oil that disguised it. The patent that put Morton's name beside his bitter rival's, Charles T. Jackson. Ether frolics. Then the three men end: Jackson's seven silent years at McLean Hospital, Morton's leap from a carriage in Central Park in 1868, and Horace Wells, the Hartford dentist who threw acid at two women on Broadway and died by his own hand in the Tombs.",
               "In the second half, Marie on what didn't fit: Wells's failed laughing gas demonstration, the Paris honors he never heard about, the patient Edward Gilbert Abbott, how Oliver Wendell Holmes gave anaesthesia its name, and Boston's Ether Monument, which names no one."],
        note="This episode describes surgery before anesthesia, an acid attack, and a suicide.",
        images=[
            ("../images/ep03/hinckley-first-operation-under-ether.jpg", "The first operation under ether, as Robert C. Hinckley painted it decades later (1882–1893): Morton with the inhaler, Warren at the patient's head, the gallery packed with students.", "Robert C. Hinckley, The First Operation with Ether. Public domain. Original at the Boston Medical Library, Francis A. Countway Library of Medicine.", "wide"),
            ("../images/ep03/board-morton-giving-ether-wellcome.jpg", "Morton giving ether, imagined by the painter Ernest Board in the early twentieth century.", "Ernest Board, oil painting. Wellcome Collection, CC BY 4.0.", "wide"),
            ("../images/ep03/warren-daguerreotype-met.jpg", "Dr. John Collins Warren, the surgeon who told the gallery, “Gentlemen, this is no humbug.”", "Southworth & Hawes, daguerreotype, about 1850. The Metropolitan Museum of Art, public domain.", ""),
            ("../images/ep03/morton-nlm.jpg", "William T. G. Morton, the dentist who held the globe.", "Courtesy of the National Library of Medicine.", ""),
            ("../images/ep03/jackson-engraving.jpg", "Charles T. Jackson, the chemist who said Morton stole the idea from him.", "Engraving. Openly licensed image via Wikimedia Commons.", ""),
            ("../images/ep03/wells-engraving.jpg", "Horace Wells, the Hartford dentist who tried laughing gas first.", "Engraving. Openly licensed image via Wikimedia Commons.", ""),
            ("../images/ep03/first-ether-demonstration-nlm.jpg", "A nineteenth-century print of the first ether demonstration.", "Courtesy of the National Library of Medicine.", ""),
            ("../images/ep03/ether-monument-1874-bpl.jpg", "The Ether Monument in the Public Garden, photographed in 1874. It names no one.", "Boston Public Library.", "wide"),
        ],
        visit="The Ether Dome is in the Bulfinch Building at Massachusetts General Hospital. The Ether Monument stands in the Boston Public Garden. Horace Wells's statue is in Bushnell Park, Hartford.",
        sources=[
            ("Wood Library-Museum, US Patent 4848", "https://woodlibrarymuseum.org/?p=2602"),
            ("Pilgrim Hall Museum, “The Ether War”", "https://www.pilgrimhall.org/the-ether-war/"),
            ("Hektoen International, “The ether controversy”", "https://hekint.org/2021/06/28/the-ether-controversy/"),
            ("Smithsonian Magazine, the Ether Dome", "https://www.smithsonianmag.com/science-nature/operating-room-where-anesthesia-first-demonstrated-now-landmark-men-claimed-credit-much-misery-180988842/"),
            ("American Medical Biographies, “Jackson, Charles Thomas”", "https://en.wikisource.org/wiki/American_Medical_Biographies/Jackson,_Charles_Thomas"),
            ("General-anaesthesia.com, “Charles Jackson”", "https://general-anaesthesia.com/people/charles-jackson.html"),
            ("Cedar Hill Foundation, “Dr. Horace Wells”", "https://cedarhillfoundation.org/notable-resident/dr-horace-wells/"),
            ("Victorian CSI, Wells's letters from the Tombs", "https://victorian-csi.blogspot.com"),
            ("Hartford Medical Society, Horace Wells walk", "https://hartfordmedicalsociety.org/take-a-walk-through-hartford-with-horace-wells-founder-of-anesthesia/"),
            ("Hartford Stage, Horace Wells in Hartford", "https://www.hartfordstage.org/stagenotes/ether-dome/tour"),
            ("Wikipedia, “Statue of Horace Wells”", "https://en.wikipedia.org/wiki/Statue_of_Horace_Wells"),
            ("Massachusetts Historical Society, the 1850 Montyon Prize", "https://www.masshist.org/database/3298"),
            ("HiMeTop, Wells and Bert monument, Paris", "https://himetop.unicampus.it/list-of-countries/france/paris/horace-wells-and-paul-bert-monument/"),
            ("Wikipedia, “Edward Gilbert Abbott”", "https://en.wikipedia.org/wiki/Edward_Gilbert_Abbott"),
            ("Massachusetts Historical Society, Object of the Month, October 2016", "https://masshist.org/object-of-the-month/october-2016"),
            ("Amusing Planet, “The Ether Monument in Boston”", "https://amusingplanet.com/2023/06/the-ether-monument-in-boston.html"),
            ("Wikiwand, “Stephen Foster”", "https://wikiwand.com/en/articles/Stephen_Foster"),
        ],
        music=["“Petunia's Peculiarium” theme.",
               "“Hard Times, Come Again No More” (Stephen Foster), Edison Male Quartet, Edison Gold Moulded Record 9120, 1905. Courtesy of University of California, Santa Barbara Library.",
               "Drawer, clock and water drip sounds: BigSoundBank (CC0).",
               "Glove snap, lecture hall, bench creak, carriage, splash, glass and cell door sounds: Pixabay."],
        extra=("More from the cabinet", '<p>Step into the aftermath yourself: <a href="https://faemayhem.github.io/Ether-Dome-Twine-/">The Ether Dome: A Tale of Three Fates</a>, Marie\'s interactive story about Morton, Jackson and Wells.</p>'),
    ),
    "ep04-turkey-for-mr-littlefield": dict(
        kicker='Season 1, Episode 4 · <span class="tag">Dark history</span>',
        title="A Turkey for Mr. Littlefield",
        tagline="November 1849, the Medical College, North Grove Street, Boston",
        desc="Sources, images and transcript for Episode 4: the disappearance of Dr. George Parkman and the trial of Professor John White Webster.",
        spotify="4rNZ58xMLPW69aYAWz4ha2", transcript="ep04-turkey-for-mr-littlefield",
        house="The turkey’s wishbone sits on a shelf in Petunia’s map room.",
        chapters=[("0:00", "The drawer opens"), ("1:55", "The man who walked"), ("4:01", "The professor's debts"),
                  ("6:45", "Friday the 23rd"), ("8:49", "The janitor"), ("12:11", "Thanksgiving Day"),
                  ("13:12", "Behind the wall"), ("14:10", "The arrest"), ("15:55", "The trial"),
                  ("18:19", "The confession"), ("19:28", "Footnotes"), ("23:37", "Goodnight"),
                  ("24:51", "From the archive: “The Prisoner's Song”")],
        story=["In November of 1849, Dr. George Parkman, one of the richest men in Boston, walked into the Medical College on North Grove Street to collect a debt, and never walked out. Petunia tells the story of the professor who owed him money, the janitor who lived in the cellar next door to the professor's laboratory, a Thanksgiving turkey nobody expected, a wall that was warm when it should have been cold, and the false teeth that went to court.",
               "In the footnotes, Marie looks at the reward money, the rumors about the janitor, the first dental evidence in an American murder trial, and the judge's words on reasonable doubt that were quoted in courtrooms for more than a century."],
        note="",
        images=[
            ("../images/ep04/parkman-likeness-nlm.jpg", "“A correct likeness of Dr. Parkman, as last seen previous to the murder.” He walked everywhere, and everyone in Boston knew that walk.", "From the New York Globe's 1850 trial report. Courtesy of the National Library of Medicine.", ""),
            ("../images/ep04/webster-trial-title-nlm.jpg", "Professor John White Webster on the title page of a trial report rushed out in 1850.", "Trial of Professor John W. Webster, Stringer & Townsend, New York, 1850. Courtesy of the National Library of Medicine.", ""),
            ("../images/ep04/littlefield-and-articles-nlm.jpg", "Ephraim Littlefield, the janitor, above drawings of the tea chest, knives, hatchet and fish hooks produced in court.", "From the New York Globe's 1850 trial report. Courtesy of the National Library of Medicine.", ""),
            ("../images/ep04/medical-college-floor-plan-nlm.jpg", "The Medical College on North Grove Street, with a plan of the ground floor: the dissecting room, the passage, and Littlefield's store room.", "From an 1850 trial report. Courtesy of the National Library of Medicine.", "wide"),
        ],
        visit="The Medical College stood on North Grove Street, beside Massachusetts General Hospital. Dr. Parkman is buried at King's Chapel Burying Ground.",
        callout=("Read the trial for yourself", '<p>The full 1850 court report, George Bemis\'s <em>Report of the Case of John W. Webster</em>, is free to read and download: <a href="https://archive.org/download/reportcasejohnw00courgoog/reportcasejohnw00courgoog.pdf">download the PDF (about 22 MB)</a>, <a href="https://archive.org/details/reportcasejohnw00courgoog">read or search it online at the Internet Archive</a>, or see <a href="https://wellcomecollection.org/works/knwn3pmg">another scanned copy at the Wellcome Collection</a>.</p>'),
        sources=[
            ("George Bemis, ed., Report of the Case of John W. Webster (Boston, 1850)", "https://archive.org/details/reportcasejohnw00courgoog"),
            ("Countway Library of Medicine, “Nathan Cooley Keep and the Parkman-Webster Murder Trial”", "https://countway.harvard.edu/news/nathan-cooley-keep-parkman-webster-murder-trial"),
            ("Massachusetts Historical Society, Object of the Month, November 2001 (the reward broadside)", "https://masshist.org/object-of-the-month/objects/november-2001-2001-11-01"),
            ("Mass Moments, “Professor's Murder Trial Begins”", "https://www.massmoments.org/moment-details/professors-murder-trial-begins/submoment/dr-george-parkman-disappears.html"),
            ("Harvard Magazine, “An Aristocrat's Killing” (2003)", "https://www.harvardmagazine.com/index%2Ephp/2003/07/an-aristocrats-killing-html"),
            ("American Experience, “Murder of Dr. Parkman” (PBS)", "https://www.pbs.org/wgbh/americanexperience/features/murder-dr-parkman"),
            ("American Experience, “Ephraim Littlefield” (PBS)", "https://www.pbs.org/wgbh/americanexperience/features/murder-ephraim-littlefield/"),
            ("Sam Kean, “The Harvard Medical School janitor who solved a murder,” Science History Institute", "https://www.sciencehistory.org/stories/disappearing-pod/the-harvard-medical-school-janitor-who-solved-a-murder/"),
            ("JSTOR Daily, “The Infamous Tale of the Murderous Chemistry Professor” (2017)", "https://daily.jstor.org/the-infamous-tale-of-the-murderous-chemistry-professor"),
            ("West End Museum, “George Parkman” (2021)", "https://thewestendmuseum.org/?p=2615"),
        ],
        music=["“Petunia's Peculiarium” theme.",
               "“The Prisoner's Song,” Vernon Dalhart, Columbia 257-D, recorded November 25, 1924. Courtesy of University of California, Santa Barbara Library.",
               "Horse and carriage: Owl, Freesound (CC BY 4.0).",
               "Turkey gobble: klankbeeld / freesound.org (CC BY 4.0).",
               "Chisel on brick: dheming, Freesound (CC BY 4.0).",
               "Cellar door and crowbar: kyles, Freesound (CC0). Trapdoor: BehanSean, Freesound (CC0).",
               "Drawer, church bells and courtroom crowd: BigSoundBank (CC0).",
               "Lamp and cabinet sounds: Pixabay."],
    ),
    "bonus-padihershef": dict(
        kicker='Bonus · <span class="tag">Medical history</span>',
        title="Padihershef, the Mummy of the Ether Dome",
        tagline="Boston Harbor, 1823, to Massachusetts General Hospital today",
        desc="Sources and transcript for the bonus episode on Padihershef, the Egyptian mummy at Massachusetts General Hospital.",
        spotify="0liGEsS58scAmuc09cfaEM", transcript="bonus-padihershef",
        house="A strip of his linen sits on a shelf in Petunia’s map room.",
        chapters=[("0:00", "The ticket"), ("1:25", "A crate from Smyrna"), ("2:14", "An ornament for the operating room"),
                  ("3:23", "The mummy on tour"), ("4:28", "Back in the Ether Dome"), ("5:40", "The scan"),
                  ("6:50", "Footnotes"), ("9:05", "Goodnight"), ("9:25", "From the archive: “Old King Tut”")],
        story=["The Egyptian mummy who arrived in Boston Harbor in a crate in 1823 and was put on show at a quarter a look to help pay the bills of the brand-new Massachusetts General Hospital. Dr. John Collins Warren's unwrapping, and the head that came off. Two years on the road from New York to Savannah.",
               "The corner of the operating room where he watched the first public ether surgery in 1846. The writing on his coffin that finally gave back his name, the 2013 CT scan, and the broom handle."],
        note="",
        images=[
            ("../images/padihershef/hinckley-first-operation-under-ether.jpg", "The operating theater where Padihershef stood through the first public ether surgery in 1846, as Robert C. Hinckley painted the scene.", "Robert C. Hinckley, The First Operation with Ether, 1882–1893. Public domain. Original at the Boston Medical Library, Francis A. Countway Library of Medicine.", "wide"),
            ("../images/ep03/warren-daguerreotype-met.jpg", "Dr. John Collins Warren, who unwrapped the mummy's head in 1823.", "Southworth & Hawes, daguerreotype, about 1850. The Metropolitan Museum of Art, public domain.", ""),
        ],
        visit="Padihershef lies in the Ether Dome at Massachusetts General Hospital in Boston, which is open to the public.",
        sources=[
            ("Mummy Mania, “An Appropriate Ornament of the Operating Room”", "https://mummymania.omeka.net/exhibits/show/in-the-beginning/an-approprate-ornament-of-the-"),
            ("Mummy Mania, “Padihershef on the Road”", "https://mummymania.omeka.net/exhibits/show/in-the-beginning/padihershef-on-the-road"),
            ("Harvard Magazine, “From Egypt to the Ether Dome” (2014)", "https://www.harvardmagazine.com/2014/01/from-egypt-to-the-ether-dome"),
            ("Atlas Obscura", "https://www.atlasobscura.com/articles/3006"),
            ("Readex Report, “American Peregrinations of a Blockhead Mummy”", "https://www.readex.com/readex-report/american-peregrinations-blockhead-mummy-not-so-eternal-rest"),
            ("N. I. Bowditch, A History of the Massachusetts General Hospital (1872)", ""),
            ("The Christian Journal and Literary Register, November 1823", ""),
        ],
        music=["“Petunia's Peculiarium” theme.",
               "“Old King Tut,” Billy Jones and Ernest Hare, Columbia A3876, 1923. Courtesy of University of California, Santa Barbara Library.",
               "Drawer, coin and bone sounds: BigSoundBank (CC0).",
               "Water lapping: ceich93, Freesound. Crowbar on wood: craigsmith, Freesound.",
               "Crowd, carriage, knock, paper, lamp, cabinet and floorboard sounds: Pixabay."],
    ),
    "ep05-worth-his-weight-in-dimes": dict(
        kicker='Season 1, Episode 5 · <span class="tag">Dark history</span>',
        title="Worth His Weight in Dimes",
        tagline="Austin and Stone's, Scollay Square, Boston",
        desc="Sources, images and transcript for Episode 5: Scollay Square's dime museums and Isaac W. Sprague, the Living Skeleton.",
        spotify="3oNqITQ03BxLQNaYP7NaDj", transcript="ep05-worth-his-weight-in-dimes",
        house="A ten-cent ticket to the museum sits on a shelf in Petunia’s map room.",
        chapters=[("0:00", "The drawer opens"), ("1:34", "A dime at the door"), ("6:19", "Up the narrow staircase"),
                  ("7:58", "Sword swallowers and the minstrel show"), ("10:52", "The curtain parts"),
                  ("15:14", "Back out into the cold"), ("16:01", "Marie steps out"), ("16:39", "Isaac Sprague, on the record"),
                  ("18:43", "Austin and Stone's"), ("19:46", "Goodnight"), ("20:52", "From the archive: “Vesti la giubba”")],
        story=["Petunia pays her ten cents and walks you through a Scollay Square dime museum, past the jars, the waxworks, the phrenologist, the dancers and the minstrel show, to the little stage at the back where Isaac W. Sprague, the Living Skeleton, stands and bows.",
               "Then Marie looks at the record. Sprague was born in East Bridgewater in 1841 and began losing weight at twelve, after a swim. P. T. Barnum hired him in 1866 at eighty dollars a week, and he got out of the fire that burned Barnum's American Museum in 1868. He married Tamar Moore and had three sons. In 1883 doctors at Rush Medical College in Chicago called his condition progressive muscular atrophy. He died in Chicago in 1887, at forty-five. And Austin and Stone's, the Scollay Square dime museum that opened in 1883 and closed in 1911."],
        note="This episode describes a preserved infant specimen, the public display of disabled people, and what a minstrel show is.",
        images=[
            ("../images/ep05/sprague-npg.jpg", "Isaac W. Sprague, photographed in the 1860s, around the time Barnum hired him.", "National Portrait Gallery, Smithsonian Institution; Frederick Hill Meserve Collection.", ""),
            ("../images/ep05/barnum-nga.jpg", "P. T. Barnum, who paid Sprague eighty dollars a week in 1866.", "Charles D. Fredricks, carte de visite, 1860s. National Gallery of Art, Washington, Gift of Funds from Robert B. Menschel and the Vital Projects Fund.", ""),
        ],
        visit="Austin and Stone's stood at 4 Tremont Row in Scollay Square, near today's New Sudbury Street. Scollay Square itself is gone; Government Center stands where it was.",
        sources=[
            ("Wikipedia, “Isaac W. Sprague”", "https://en.wikipedia.org/wiki/Isaac_W._Sprague"),
            ("“A Talking Skeleton,” Brooklyn Daily Eagle, 1883, reprinted by Afflictor", "https://afflictor.com/?p=32363"),
            ("Wikipedia, “Austin and Stone's Dime Museum”", "https://en.wikipedia.org/wiki/Austin_and_Stone%27s_Dime_Museum"),
            ("When and Where in Boston, Austin and Stone's", "https://whenandwhereinboston.org/?p=40610"),
            ("ShowHistory, “Life of Isaac W. Sprague” pamphlet", "https://showhistory.com/node/1799"),
            ("Fred Allen, Much Ado About Me (1956)", ""),
        ],
        music=["“Petunia's Peculiarium” theme.",
               "“Vesti la giubba” (Ruggero Leoncavallo, from Pagliacci), Carlo Albani with the Victor Orchestra, Victor 74097, 1907. Courtesy of University of California, Santa Barbara Library.",
               "“Maple Leaf Rag” (Scott Joplin), Fred Van Eps, banjo, Indestructible 823, about 1908. Courtesy of University of California, Santa Barbara Library.",
               "Drawer and wind sounds: BigSoundBank (CC0). Gas hiss: kyles, Freesound (CC0).",
               "Carriage, crowd, door knock, lamp, cabinet, footstep and stair sounds: Pixabay."],
    ),
    "ep06-boon-appetit": dict(
        kicker='Season 1, Episode 6 · <span class="tag">Dark history</span>',
        title="Boon Appétit",
        tagline="December 1710, Boon Island, off York, Maine",
        desc="Sources and transcript for Episode 6: the wreck of the Nottingham Galley on Boon Island, and the two accounts of what the survivors did.",
        spotify="1fet7oP2iwjuxGEWfpxsG2", transcript="ep06-boon-appetit",
        house="The Nottingham Galley stands in a bottle on Petunia’s mantel, with her mast snapped.",
        chapters=[("0:00", "The drawer opens"), ("1:41", "Late in the year"), ("3:46", "The rock"), ("5:47", "The boat"),
                  ("7:26", "The raft"), ("9:15", "The carpenter"), ("11:20", "Fire"), ("13:19", "Footnotes"),
                  ("21:31", "Goodnight"), ("22:33", "From the archive: “Rocked in the Cradle of the Deep”")],
        story=["In December 1710 the Nottingham Galley, bound from Ireland for Boston with butter and cheese, ran onto Boon Island, a bare rock about six miles off York, Maine. Fourteen men were aboard. Ten were taken off alive twenty-four days later. They had no fire and three small cheeses, and they ate the ship's carpenter. The next summer, a London bookseller sold two sworn accounts of those twenty-four days: one by Captain John Dean, and one by his mate, boatswain and a sailor, who said the captain wrecked the ship on purpose, proposed eating the body and ate more than anyone. Petunia gives each side its say and lets you decide whose sixpence you would have spent.",
               "Then Marie looks at the record: the version Dean rewrote in 1726, the coroner called to the beach at Wells, the old calendar, where the island's name may come from, the cannon raised in 1995, the lighthouse, Kenneth Roberts' novel, the legend of Katherine Bright, and what became of Captain Dean."],
        note="This episode describes cannibalism, death by exposure and an assault.",
        images=[
            ("../images/ep06/chase-shipwreck-loc.jpg", "A ship breaking up on the rocks in a winter sea, drawn by the marine painter Harry Chase.", "Harry Chase, pen and ink. Library of Congress.", "wide"),
            ("../images/ep06/dean-narrative-1711-title.jpg", "Captain Dean's side of the story, sold in London in 1711.", "John Dean, A Narrative of the Sufferings, Preservation and Deliverance of Capt. John Dean and Company, 1711; from William Abbatt's reprint, Tarrytown, 1917. Public domain.", ""),
            ("../images/ep06/true-account-1711-title.jpg", "The crew's answer, from the same bookseller: the captain's “Obstinacy,” the French, and the companion they were forced to eat. Price six pence.", "Christopher Langman, Nicholas Mellen and George White, A True Account of the Voyage of the Nottingham-Galley, London, 1711. Public domain.", ""),
            ("../images/ep06/deane-1762-fifth-edition-title.jpg", "Fifty years on, Deane's narrative was in its fifth edition, and he was His Majesty's Consul at Ostend.", "John Deane, A Narrative of the Shipwreck of the Nottingham Galley, fifth edition, 1762. Public domain.", ""),
        ],
        visit="Boon Island lies about six miles off York, Maine. There is no landing for visitors; its lighthouse can be seen from the shore at York on a clear day.",
        sources=[
            ("John Dean, A Narrative of the Sufferings, Preservation and Deliverance of Capt. John Dean and Company (London, 1711)", "https://www.gutenberg.org/ebooks/51457"),
            ("Christopher Langman, Nicholas Mellen and George White, A True Account of the Voyage of the Nottingham-Galley (London, 1711)", "https://www.gutenberg.org/ebooks/52769"),
            ("John Deane, A Narrative of the Shipwreck of the Nottingham Galley, revised edition (1726)", "https://archive.org/details/bim_eighteenth-century_a-narrative-of-the-shipw_dean-john_1726"),
            ("Warren C. Riess, “Nottingham Galley at Boon Island: History, Archaeology, and Novel,” The Northern Mariner 18 (2008)", "https://tnm.journals.yorku.ca/index.php/default/article/download/353/335"),
            ("Down East, September 1995, on the cannon expedition", "https://digitalcommons.portlandlibrary.com/news_downeast/2108"),
            ("Wikipedia, “John Deane (sailor)”", "https://en.wikipedia.org/wiki/John_Deane_(sailor)"),
            ("Wikipedia, “Boon Island”", "https://en.wikipedia.org/wiki/Boon_Island"),
            ("J. Dennis Robinson, “Horrific Boon Island Wreck Has Portsmouth Link,” SeacoastNH", "https://www.seacoastnh.com/horrific-boon-island-wreck-has-portsmouth-link/"),
            ("Leslie Landrigan, “The Boon Island Cannibals of Maine,” New England Historical Society", "https://newenglandhistoricalsociety.com/the-boon-island-cannibals-of-maine/"),
            ("U.S. Coast Guard Historian's Office, Boon Island Light", "https://www.history.uscg.mil/Browse-by-Topic/Assets/Land/All/Article/1900749/boon-island-light/"),
            ("U.S. Lighthouse Society, Boon Island Lighthouse", "https://uslhs.org/resources/keepers-log/select-articles/boon-island-lighthouse"),
            ("New England Lighthouse Treasures, hauntings at Boon Island Light", "https://www.nelights.com/blog/hauntings-at-boon-island-lighthouse-in-maine/"),
            ("Wellcome Collection, the 1762 edition", "https://wellcomecollection.org/concepts/nfscegya"),
            ("Kenneth Roberts, Boon Island (Doubleday, 1956)", ""),
            ("Andrew Vietze and Stephen Erickson, Boon Island: A True Story of Mutiny, Shipwreck, and Cannibalism (2012)", ""),
        ],
        music=["“Petunia's Peculiarium” theme.",
               "“Rocked in the Cradle of the Deep” (words by Emma Willard, music by Joseph P. Knight), William F. Hooley, Victor, 1904. Courtesy of the Library of Congress National Jukebox.",
               "Drawer, cliff waves, gulls and wind sounds: BigSoundBank (CC0).",
               "Storm waves: crosbychris, Freesound. Wood breaking: InspectorJ, Freesound (CC BY 4.0). Wood planks: LampEight, Freesound.",
               "Lamp and cabinet sounds: Pixabay."],
    ),
    "ep07-a-long-winters-nap": dict(
        release="2026-12-20",
        kicker='Season 1, Episode 7 · <span class="tag">Dark history</span>',
        title="A Long Winter's Nap",
        tagline="Christmas Eve 1919, the American House, Chicopee Falls, Massachusetts",
        desc="Sources, images and transcript for Episode 7: the poisoned Christmas whiskey of 1919 and the Brooklyn undertaker who sold it.",
        spotify="6cUBqzifhmZUbzPgkpKoQg", transcript="ep07-a-long-winters-nap",
        house="The little brown bottle, label and all, sits corked on a shelf in Petunia’s map room.",
        chapters=[("0:00", "The drawer opens"), ("1:27", "A dry Christmas"), ("3:09", "The American House"),
                  ("4:20", "The waiting"), ("4:54", "Christmas Day"), ("6:18", "What it does"),
                  ("7:52", "Back down the river"), ("8:50", "The undertaker"), ("9:24", "The fight on the canal"),
                  ("11:47", "Who paid"), ("12:45", "Marie's footnotes"), ("16:35", "Christmas, 1926"),
                  ("19:11", "Goodnight"), ("20:16", "From the archive: “Just a Little Drink”")],
        story=["On Christmas Eve, 1919, three weeks before national Prohibition, word went up the Connecticut River that good French whiskey had come in. At the American House in Chicopee Falls, men off their shifts at the Fisk tire plant stopped in for one. By Christmas Day they were going blind, and within the week dozens were dead in Chicopee, Holyoke, Springfield and Hartford. Petunia follows the bottle back down the river to New Haven, New York, and a Brooklyn undertaker named John Romanelli, who knew exactly what wood alcohol was for.",
               "In the footnotes, Marie looks at why every death toll is different, the dates, the American House, the trials nobody can find, Romanelli's later life, the government's own poisoned alcohol, Christmas Eve 1926 at Bellevue Hospital, Dr. Charles Norris, and the cure nobody knew about in 1919."],
        note="This episode describes a mass poisoning, deaths at Christmas, blindness, and a street fight with gunfire.",
        images=[],  # Marie's downloads can go in images/ep07/
        visit="The American House stood at Main and Court Streets in Chicopee Falls, roughly where the district court building is today.",
        sources=[
            ("New England Historical Society, “The 1919 Christmas Eve Massacre and the Mobster Who Got Away With Murder”", "https://newenglandhistoricalsociety.com/1919-christmas-eve-massacre-and-mobster-got-away-murder/"),
            ("U.S. Deadly Events, “1919, Dec 25-30, Wood Alcohol Poisoning”", "https://www.usdeadlyevents.com/?p=4963"),
            ("Harrisburg Telegraph, 27 December 1919, page 1", "https://panewsarchive.psu.edu/lccn/sn85038411/1919-12-27/ed-1/seq-1/ocr/"),
            ("Harrisburg Telegraph, 27 December 1919, page 5", "https://panewsarchive.psu.edu/lccn/sn85038411/1919-12-27/ed-1/seq-5/ocr/"),
            ("Smithfield Herald, 30 December 1919, page 1", "https://newspapers.digitalnc.org/lccn/sn92073982/1919-12-30/ed-1/seq-1/ocr/"),
            ("Chicago Sunday Tribune, 28 December 1919, “Fight Poison Liquor; 91 Die In 13 Cities”", "https://ecuip.lib.uchicago.edu/diglib/social/chi1919/aline/a3/7deaths.html"),
            ("The Dominion (Wellington), 30 December 1919, “Wood-Alcohol Poisoning”", "https://paperspast.natlib.govt.nz/newspapers/DOM19191230.2.41"),
            ("Chicopee Archives Online, The American House, 1919", "https://www.chicopeepubliclibrary.org/archives/items/show/9285"),
            ("Jacqueline T. Lynch, A Tragic Toast to Christmas (2024)", ""),
            ("Joseph Alexiou, Gowanus: Brooklyn's Curious Canal (NYU Press, 2015)", ""),
            ("Rob Stephenson, The Neighborhoods, “Gowanus - Brooklyn”", "https://theneighborhoods.substack.com/p/gowanus-brooklyn"),
            ("Federal Judicial Center, “Prohibition in the Federal Courts: A Timeline”", "https://www.fjc.gov/history/exhibits/prohibition-in-federal-courts-timeline"),
            ("Cornell LII, “Eighteenth Amendment: Proposal and Ratification”", "https://www.law.cornell.edu/constitution-conan/amendment-18/proposal-and-ratification-of-the-eighteenth-amendment"),
            ("StatPearls, “Methanol Toxicity”", "https://www.ncbi.nlm.nih.gov/books/NBK482121/"),
            ("American Academy of Clinical Toxicology, treatment of methanol poisoning", "https://pubmed.ncbi.nlm.nih.gov/12216995/"),
            ("Deborah Blum, “How the Government Poisoned People During Prohibition,” History News Network", "https://historynewsnetwork.org/article/123659"),
            ("Deborah Blum, “The Chemist's War,” Slate", "https://www.slate.com/id/2245188/"),
            ("National Geographic, “Americans knew their booze was poisoned, and drank it anyway”", "https://www.nationalgeographic.com/history/article/government-poison-alcohol-prohibition"),
            ("Atlas Obscura, poison alcohol during Prohibition", "https://atlasobscura.com/articles/poison-alcohol-prohibition"),
            ("JSTOR Daily, “The Darker Side of Prohibition”", "https://daily.jstor.org/darker-side-prohibition"),
        ],
        music=["“Petunia's Peculiarium” theme.",
               "“Just a Little Drink,” Paul Whiteman and His Orchestra, 1925. Public domain.",
               "Drawer, cork, pour, wind, clock and church bell sounds: BigSoundBank (CC0).",
               "Bar chatter, footsteps in snow, lamp and cabinet sounds: Pixabay."],
    ),
    "ep08-the-telephone-in-the-tomb": dict(
        release="2026-12-27",
        kicker='Season 1, Episode 8 · <span class="tag">Dark history</span>',
        title="The Telephone in the Tomb",
        tagline="December 1910, the receiving tomb at Mount Auburn Cemetery",
        desc="Sources and transcript for Episode 8: Mary Baker Eddy's winter in the receiving tomb at Mount Auburn, the guards, the telephone, and the safety coffins before it.",
        spotify="35gkl2gUYiZS3vFkjMzyAo", transcript="ep08-the-telephone-in-the-tomb",
        chapters=[("0:00", "The drawer opens"), ("1:41", "The winter vault"), ("3:24", "A death at Chestnut Hill"),
                  ("4:41", "The sealing"), ("5:33", "The watch"), ("7:29", "Bells for the dead"),
                  ("11:38", "She will rise"), ("13:19", "Into the concrete"), ("14:16", "The centurion"),
                  ("15:00", "Spring"), ("16:08", "Marie's footnotes"), ("23:57", "Goodnight"),
                  ("25:24", "From the archive: “Auld Lang Syne”")],
        story=["In December 1910, Mary Baker Eddy, the founder of Christian Science, died at eighty-nine and went into the receiving tomb at Mount Auburn Cemetery. Her people sealed her in a bronze coffin, wired the vault for electric light, put a telephone on the wall, and locked guards inside with her day and night. Then, on the day before New Year's Eve, her old pupil Augusta Stetson told the newspapers that Mrs. Eddy would rise again. Petunia walks out to Mount Auburn in the snow to see the watch for herself, by way of the safety coffins of the 1800s and one very unlucky assistant.",
               "Then Marie's footnotes: the telephone legend you'll still hear around Boston, the concrete grave and the memorial built over it, Mount Auburn's receiving tombs, Robert Todd Lincoln's 597 days in a Vermont vault, a Dartmouth body-snatching in 1895, Augusta Stetson's last years, and why northern New England still buries its winter dead in the spring. And a letter arrives from someone who signs himself A."],
        note="This episode describes death and burial, grave robbing for anatomy, and one footnote mentions a suicide. Nothing graphic.",
        images=[],
        visit="Mrs. Eddy's memorial is at Mount Auburn Cemetery in Cambridge. Of the two receiving tombs she may have waited in, the one on Greenbrier Path is still standing.",
        sources=[
            ("Mary Baker Eddy Library, “The Mary Baker Eddy Memorial in Mount Auburn Cemetery”", "https://www.marybakereddylibrary.org/research/memorial-in-mt-auburn-cemetary/"),
            ("AP, “Mary Baker Glover Eddy dies of pneumonia,” 4 December 1910", "https://newspapers.lib.utah.edu/details?id=7370082"),
            ("AP, “Burial of Mrs. Eddy,” December 1910", "https://newspapers.lib.utah.edu/details?id=7372096"),
            ("The Dominion (Wellington), 25 February 1911, “Mrs. Eddy's Funeral: Armed Men Guard the Body”", "https://paperspast.natlib.govt.nz/newspapers/DOM19110225.2.77"),
            ("The Dominion (Wellington), 11 February 1911, “Mrs. Eddy”", "https://paperspast.natlib.govt.nz/newspapers/DOM19110211.2.89"),
            ("Evening Post (Wellington), 17 February 1911, “Christian Scientists”", "https://paperspast.natlib.govt.nz/newspapers/EP19110217.2.17"),
            ("New York Tribune, 30 December 1910, page 1", "https://chroniclingamerica.loc.gov/lccn/sn83030214/1910-12-30/ed-1/seq-1/"),
            ("New Zealand Herald, 23 November 1928, “Mrs. Augusta Stetson”", "https://paperspast.natlib.govt.nz/newspapers/NZH19281123.2.17"),
            ("Mary Baker Eddy Papers, “Augusta E. Stetson”", "https://mbepapers.org/people/person_stetson_augusta.html"),
            ("Mount Auburn Cemetery, “Auburn Court Crypts and Historic Receiving Tomb”", "https://mountauburn.org/?p=5283"),
            ("Franz Vester, US Patent 81,437, “Improved Burial-Case,” 1868", "https://patents.google.com/patent/US81437"),
            ("Michel de Karnice-Karnicki, US Patent 572,119, 1896", "https://patents.google.com/patent/US572119"),
            ("Seven Days, “What Are Those Stone Caves in Many Vermont Cemeteries?”", "https://www.sevendaysvt.com/arts-culture/what-are-those-stone-caves-in-many-vermont-cemeteries-31528778/"),
            ("Times Argus, “Dr. Gifford: From body snatcher to hospital founder”", "https://www.timesargus.com/dr-gifford-from-body-snatcher-to-hospital-founder/article_8dfe14a9-745b-5888-8e5d-0e8d44fd7fc7.html"),
            ("Universal Hub, “The phone at Mary Baker Eddy's tomb” (reader comments)", "https://universalhub.com/node/77378"),
            ("Discography of American Historical Recordings, Frank C. Stanley", "https://adp.library.ucsb.edu/names/100299"),
        ],
        music=["“Petunia's Peculiarium” theme.",
               "“Auld Lang Syne,” Frank C. Stanley, Victor 4328, 1905. Courtesy of University of California, Santa Barbara Library.",
               "Drawer, vault door, iron gate, telephone bell, clock and church bell sounds: BigSoundBank (CC0).",
               "Winter wind, footsteps in snow, paper, lamp and cabinet sounds: Pixabay.",
               "Atticus is voiced by Max."],
    ),
}


import json as _json
MORE_LINKS = _json.load(open(os.path.join(ROOT, "tools", "more_links.json")))


def chapters_html(chs):
    rows = "\n".join(f'        <li><span class="t">{t}</span> {E(name)}</li>' for t, name in chs)
    return f"""    <details class="chapters" open>
      <summary>Chapters</summary>
      <ol>
{rows}
      </ol>
    </details>
"""


# ---------------------------------------------------------------------------
# PENDING: episodes that are finished but not released yet. Not built.
# On release day: add its Spotify episode id and transcript, then move the entry
# into NEW_EPISODES, build, and do the rest of the new-episode checklist.
PENDING_EPISODES = {
    "ep09-the-barrels-in-the-charles": dict(   # out Sun 3 Jan 2027. Still to add: spotify id, chapters and transcript (from the final mix), images (images/ep09/)
        release="2027-01-03",
        kicker='Season 1, Episode 9 · <span class="tag">Dark history</span>',
        title="The Barrels in the Charles",
        tagline="November 1872, the Charles River, and a stable on Hunneman Street",
        desc="Sources, images and transcript for Episode 9: the murder of Abijah Ellis, 1872, the trial of Leavitt Alley, and an early try at blood evidence.",
        spotify="", transcript="ep09-the-barrels-in-the-charles",
        house="A microscope slide has turned up in the drawer of Petunia’s desk, in the study on the front page. Listen for the glass.",
        chapters=[],
        story=["On the afternoon of November 6, 1872, two barrels came down the Charles River. Men from the gas-works in Cambridge hauled them ashore and found a man inside, packed in wood shavings and horse manure. He was Abijah Ellis, a real estate broker known all over Boston. A scrap of brown paper among the shavings led the police to a stable in Roxbury, and to Leavitt Alley, who owed Mr. Ellis money. There was blood under the manure and blood on Alley's clothes. He said it came from a sick horse. At his trial the doctors brought out a microscope, and Petunia was paying attention.",
               "Then Marie's footnotes: the police chief who wrote a book, the sickness that took the city's horses, the Great Boston Fire, the test that could finally tell a man's blood from a horse's, what one juror told the Globe years later, and the dam under Beacon Street."],
        note="This episode describes a murder and a dismemberment.",
        images=[],  # Marie's downloads go in images/ep09/
        visit="The old Mill-dam, where witnesses said they saw Alley's wagon, is under Beacon Street, from the foot of Beacon Hill to Kenmore Square.",
        sources=[
            ("Robert Wilhelm, Murder by Gaslight, “The Boston Barrel Tragedy”", "http://www.murderbygaslight.com/2011/09/boston-barrel-tragedy.html"),
            ("Franklin Fiske Heard, Report of the Trial of Leavitt Alley (Little, Brown, 1875), Wellcome Collection", "https://wellcomecollection.org/works/bkkrtfaf"),
            ("Portland Daily Press, 11 November 1872, “The Charles River Horror”", "https://digitalmaine.com/cgi/viewcontent.cgi?params=%2Fcontext%2Fpdp_1872%2Farticle%2F1175%2F&path_info=uuw96kmkck0uatarfjilvqp8lqfrs1rw.pdf"),
            ("Mass Moments, “Great Fire Devastates Boston”", "https://www.massmoments.org/moment-details/great-fire-devastates-boston.html"),
            ("Boston Public Library, “The Great Boston Fire of 1872”", "https://www.bpl.org/blogs/post/the-great-boston-fire-of-1872/"),
            ("Wikipedia, “Great Boston Fire of 1872”", "https://en.wikipedia.org/wiki/Great_Boston_Fire_of_1872"),
            ("JSTOR Daily, “Civilization without Horses: The Epizootic of 1872”", "https://daily.jstor.org/civilization-without-horses-the-epizootic-of-1872"),
            ("Boston College, Ellerton J. Brehaut collection of Edward Hartwell Savage papers", "https://findingaids.bc.edu/repositories/2/resources/201"),
            ("Edward H. Savage, Police Records and Recollections; or, Boston by Daylight and Gaslight (1873)", ""),
            ("Wikipedia, “Paul Uhlenhuth”", "https://en.wikipedia.org/wiki/Paul_Uhlenhuth"),
            ("Wikipedia, “Boston and Roxbury Mill Dam”", "https://en.wikipedia.org/wiki/Boston_and_Roxbury_Mill_Dam"),
            ("Massachusetts Historical Society, Boston and Roxbury Mill Corporation records", "https://www.masshist.org/collection-guides/view/fa0342"),
            ("UCSB Cylinder Audio Archive, “Asleep in the Deep”", "https://alexandria.ucsb.edu/lib/ark:/48907/f3pv6hsd"),
        ],
        music=["“Petunia's Peculiarium” theme.",
               "“Asleep in the Deep,” William Meyer, Edison Blue Amberol 2710, 1915. Courtesy of University of California, Santa Barbara Library.",
               "Glass ting: BigSoundBank 2887 (CC0).",
               "River (ceich93, 318064), barrel lid (craigsmith, 438345) and distant fire (483318): Freesound (CC0).",
               "Horse stable ambience: dobroide, Freesound 392637 (CC BY 4.0).",
               "Horse stable snort and stomp: BudgetPixel (CC BY 4.0)."],   # check against the final mix
    ),
}


def figure(src, cap, credit, cls):
    c = f' class="{cls}"' if cls else ""
    return (f'      <figure{c}><a href="{src}"><img src="{src}" alt="{E(cap)}" loading="lazy"></a>'
            f'<figcaption>{E(cap)}<span class="credit">{E(credit)}</span></figcaption></figure>')


def build_episode(slug, d):
    up = "../"
    parts = [head(f"{d['title']} | Petunia's Peculiarium", d["desc"], up),
             header(up, d["kicker"], f'<a href="../">{E(d["title"])}</a>', E(d["tagline"])),
             nav(up),
             '  <main class="wrap">\n',
             f"""    <div class="listen">
      <p><strong>Listen:</strong> <a href="https://open.spotify.com/episode/{d['spotify']}">Listen to this episode on Spotify</a> · <a href="../transcripts/{d['transcript']}.html">Read the transcript</a></p>
      <iframe title="Play this episode on Spotify" src="https://open.spotify.com/embed/episode/{d['spotify']}?utm_source=generator&amp;theme=0" height="152" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy"></iframe>
    </div>
""",
             chapters_html(d["chapters"]),
             "    <h2>The story</h2>\n"]
    parts += [f"    <p>{E(p)}</p>\n" for p in d["story"]]
    if d.get("note"):
        parts.append(f'    <p class="content-note"><strong>Content note:</strong> {E(d["note"])}</p>\n')
    if d.get("images"):
        parts.append('    <h2>Images</h2>\n    <div class="gallery">\n')
        parts.append("\n".join(figure(*i) for i in d["images"]) + "\n    </div>\n")
    if d.get("callout"):
        h, body = d["callout"]
        parts.append(f'    <h2>{E(h)}</h2>\n    <div class="callout">{body}</div>\n')
    parts.append(f"    <h2>Visit</h2>\n    <p>{E(d['visit'])}</p>\n")
    more = MORE_LINKS.get(slug)
    if more:
        parts.append('    <h2>See more online</h2>\n    <ul class="more-links">\n')
        for n, u, w in more:
            parts.append(f'      <li><a href="{E(u)}">{E(n)}</a><br><span class="why">{E(w)}</span></li>\n')
        parts.append('    </ul>\n')
    if d.get("house"):   # what from this story is in the house, so readers know to go and look (Marie, 21 Dec 2026)
        parts.append(f'    <p class="in-house"><strong>In the house:</strong> {E(d["house"])} <a href="../">Take the brass key from its hook</a> on the front page and go in.</p>\n')
    parts.append('    <h2>Sources</h2>\n    <ol class="sources">\n')
    for name, url in d["sources"]:
        parts.append(f'      <li><a href="{E(url)}">{E(name)}</a></li>\n' if url else f"      <li>{E(name)}</li>\n")
    parts.append("    </ol>\n")
    parts.append('    <h2>Music and sound</h2>\n    <ul class="credits">\n'
                 + "".join(f"      <li>{E(m)}</li>\n" for m in d["music"]) + "    </ul>\n")
    if d.get("extra"):
        h, body = d["extra"]
        parts.append(f"    <h2>{E(h)}</h2>\n    {body}\n")
    parts.append(f'    <p class="tx-link"><a href="../transcripts/{d["transcript"]}.html">Read the full transcript &rarr;</a></p>\n')
    parts.append("  </main>\n")
    parts.append(footer(up))
    open(os.path.join(ROOT, "episodes", f"{slug}.html"), "w").write("".join(parts))


if __name__ == "__main__":
    build_transcripts()
    for slug, d in NEW_EPISODES.items():
        build_episode(slug, d)
    print("built", len(TRANSCRIPTS), "transcripts and", len(NEW_EPISODES), "episode pages")
