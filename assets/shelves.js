/* Petunia's shelves (16 Dec 2026, from Marie's 20 answers): tap a bookcase and read what's on it, shelf by shelf.
   Every title has a line from Petunia. The sensation novels and romances are in baskets to the side: not on show, not hidden.
   Behind one book: letters, tied in black ribbon. Window.PeculiariumShelves.open('study' | 'library' | 'occult' | 'private' | 'penelope' | 'land') */
(function () {
  "use strict";
  var B = {
    anat: ["Anatomy and medicine", [
      ["Vesalius, De humani corporis fabrica (1543)", "He looked, instead of believing Galen. Everything I do starts there. The cat is named for him, and has never read him."],
      ["Gray, Anatomy, Descriptive and Surgical (1858)", "First edition. Henry Carter’s drawings are better than Gray’s prose, and I’ve said so in the margins."],
      ["John Hunter, A Treatise on the Blood (1794)", "A collector after my own heart. He bought the Irish Giant against the man’s dying wishes. I admire the science and I’d have stopped him."],
      ["Semmelweis, The Etiology of Childbed Fever (1861)", "Wash your hands. That’s the whole book. They put him in an asylum for it."],
      ["Elizabeth Blackwell, Pioneer Work in Opening the Medical Profession to Women", "Geneva College, 1849. They admitted her as a joke. The joke graduated first in her class."],
      ["Harriot Hunt, Glances and Glimpses (1856)", "Boston’s own. Harvard let her in and then let her out again when the men complained."],
      ["Holmes, The Contagiousness of Puerperal Fever (1843)", "Oliver Wendell Holmes said it before Semmelweis, on Beacon Hill. Nobody listened to him either."],
      ["Burton, The Anatomy of Melancholy", "Never finished it. Nobody has. It’s the only book in the house that reads you back."],
      ["Darwin, On the Origin of Species", "Atticus borrows it to argue with."],
      ["J. Marion Sims, Clinical Notes on Uterine Surgery (1866)", "Facing the wall, where it belongs. I don’t discuss him. Read the note."],
      ["Mary Roach, Stiff (2003)", "She thinks she’s being cheeky. She’s being accurate. I laughed out loud, and I don’t, often."]
    ]],
    goth: ["Gothic and horror", [
      ["Mary Shelley, Frankenstein (1818)", "She got most of it right. The lightning is optional."],
      ["Edgar Allan Poe, Tales", "Born in Boston, disowned it, and we disowned him back. The Premature Burial is the only how-to on the shelf."],
      ["Hawthorne, Rappaccini’s Daughter", "A poison garden and a girl who is the poison. I see nothing wrong with her."],
      ["Le Fanu, Carmilla", "Slow, and lovely, and nobody is sorry enough at the end."],
      ["Stevenson, The Body Snatcher and Jekyll and Hyde", "One is about resurrection men and the other is about chemistry. I keep them together for company."],
      ["Gilman, The Yellow Wallpaper", "Prescribed rest. The rest cure has killed more women than arsenic."],
      ["Machen, The Great God Pan", "Brain surgery to see the god Pan. Poor technique. Excellent results."],
      ["Stoker, Dracula (1897)", "Four blood transfusions from four men and not one of them asked about blood type. I have notes."],
      ["Lovecraft, Pickman’s Model", "A painter with my surname and a cellar full of things. No relation. Probably."],
      ["Charlotte Brontë, Jane Eyre (1847)", "Read it for the wife in the attic. Everyone does, eventually. Nobody in that house asks who carried her meals up."],
      ["Hawthorne, The House of the Seven Gables (1851)", "A Salem family, a house, and a curse that comes down with the furniture. Hawthorne had relatives. So do I."],
      ["Goethe, Faust (1808)", "A learned man bargains with a spirit for more of everything. My father read it as a manual. I read it as a warning, and then as a manual."],
      ["Marlowe, Doctor Faustus (1604)", "The older bargain, and the shorter one. Twenty-four years, then the bill. Somebody in my family should have read the last act."],
      ["Poe, The Facts in the Case of M. Valdemar (1845)", "A man held between living and dead by a mesmerist, still talking. I keep it by the bed. I won’t say why."],
      ["Poe, The Premature Burial (1844)", "He catalogues people buried alive, then builds himself a coffin with a bell. Somebody in this family took him at his word."],
      ["Shirley Jackson, The Haunting of Hill House", "A house that wants someone. I recognised the house."]
    ]],
    cookold: ["Celandine’s, on the top shelf", [
      ["Hannah Woolley, The Queen-like Closet (1670)", "Cordials, candied flowers and physic, by a woman who wrote for her living and put her own name on it. My aunt copied half of it into her own book and improved the doses."],
      ["Culpeper, The Complete Herbal (1653)", "Every herb, and which planet looks after it. The doctors hated him for writing it in English. It’s the most used book on the shelf. Some of the stains are still damp."],
      ["Eliza Smith, The Compleat Housewife (1727)", "Dinner in the front, medicine in the back. In 1742 it was the first cookbook printed in the colonies. My aunt started at the back."],
      ["Hannah Glasse, The Art of Cookery Made Plain and Easy (1747)", "It says “By a Lady” on the front, and for years people said a man must have written it. She’s been dead since 1770 and I’m still cross."],
      ["Susannah Carter, The Frugal Housewife (Boston, 1772)", "The Boston printing. Paul Revere engraved the plates that show you how to carve. A steady hand with a joint, that man."],
      ["Amelia Simmons, American Cookery (Hartford, 1796)", "The first cookbook by an American. She signed it “An American Orphan.” I’ve always thought that was a strong opening."]
    ]],
    cookhers: ["Petunia’s own", [
      ["Dr. Kitchiner, The Cook’s Oracle (1817)", "A doctor who cooked, and tested every recipe on his friends. I’ve been told not to use that as a precedent."],
      ["Mary Randolph, The Virginia House-Wife (1824)", "“Method is the soul of management,” she says. I have it pinned up over the slab."],
      ["Lydia Maria Child, The Frugal Housewife (Boston, 1829)", "For those who are not ashamed of economy. She uses every part of the animal. So do I, but she stops sooner."],
      ["Eliza Acton, Modern Cookery for Private Families (1845)", "She lists what you need and how long it takes, at the end of every recipe. Nobody had thought of it. I do the same with my own notes."],
      ["Gray, Anatomy (1858), the kitchen copy", "The clean one is in the library. This one lives here because it’s the only book on the shelf that shows you where the joints are."],
      ["Mrs. Beeton, The Book of Household Management (1861)", "Pigeon pie with the feet in the crust. Toast sandwiches. Calf’s head, boiled whole. People say I’m odd, and she sold sixty thousand copies the first year."],
      ["Malinda Russell, A Domestic Cook Book (1866)", "A free Black woman from Tennessee, robbed on the road, who wrote this to pay her way home. Paw Paw, Michigan. Hardly a copy left in the world. This one doesn’t leave the kitchen."],
      ["Maria Parloa, Miss Parloa’s New Cook Book (1880)", "She taught cooking in Boston to anybody who’d sit down and listen. I sat at the back and took notes on the knives."],
      ["Abby Fisher, What Mrs. Fisher Knows About Old Southern Cooking (1881)", "Born in slavery. She couldn’t read or write, so she said it all aloud and somebody took it down. Her pickles won medals. Mine have won nothing, and I’ve asked."],
      ["Mrs. D. A. Lincoln, Boston Cook Book (1884)", "The Boston Cooking School, before Miss Farmer had it. I went for a term. I was asked not to bring my own ingredients."],
      ["Fannie Farmer, The Boston Cooking-School Cook Book (1896)", "Level measurements. One level teaspoon, always. She did for flour what I’d like to do for arsenic."]
    ]],
    cooknew: ["Newer ones, mixed in", [
      ["Rombauer, Joy of Cooking (1931)", "Chatty. The later printings tell you how to skin a squirrel, with a picture, and they’re very pleasant about it."],
      ["Child, Bertholle and Beck, Mastering the Art of French Cooking (1961)", "Mrs. Child, of Cambridge, just over the river. Not afraid of butter, and not afraid of a whole dead animal. I’d have hired her on the spot."],
      ["Schwabe, Unmentionable Cuisine (1979)", "A professor of veterinary medicine, on eating everything other people won’t. I’ve cooked my way through most of it. He’s right about the brains."]
    ]],
    poet: ["Poetry", [
      ["Poe, The Raven and other poems", "Nevermore. He says it like a man who never dissected a raven."],
      ["Emily Dickinson, Poems (1890)", "Because I could not stop for Death. A Massachusetts woman who stayed in her room. I understand her entirely."],
      ["Christina Rossetti, Goblin Market", "Read it aloud once, at a dinner. We weren’t asked back."],
      ["Byron, Darkness, and Shelley, Ozymandias", "The summer of 1816, no sun, a villa in Geneva, and Frankenstein at the end of it. The best bad weather in history."]
    ]],
    newer: ["Since 1861", [
      ["Bram Stoker, The Lady of the Shroud", "A ghost bride who isn’t a ghost. I enjoyed being fooled."],
      ["H. Rider Haggard, She", "She who must be obeyed. A reasonable request."],
      ["Gaston Leroux, The Phantom of the Opera", "A man in the cellar of the opera house, and a woman who goes down to him anyway."],
      ["Fouqué, Undine", "A water spirit marries a knight for a soul. She should have asked for something better."],
      ["Madame de Villeneuve, La Belle et la Bête", "The long version. The Beast is much more interesting before he turns back."]
    ]],
    basket: ["In the basket by the chair", [
      ["Varney the Vampire", "A penny dreadful, two hundred and thirty-two chapters. I was eleven. I hid it from Mother in the coal scuttle."],
      ["Sweeney Todd, The String of Pearls", "Penny dreadful. I worked out the pie trick by chapter three."],
      ["Matthew Lewis, The Monk", "Harrumph."],
      ["Mary Elizabeth Braddon, Lady Audley’s Secret", "Bigamy, a well, and a fire. I don’t read these. Somebody keeps leaving them here."],
      ["Wilkie Collins, The Woman in White", "I read it for the asylum details. Only for those."],
      ["Marie Corelli, The Sorrows of Satan", "Satan as a handsome Prince. Harrumph. Page 212 is dog-eared. By someone else."],
      ["Three modern paperbacks with a doctor on the cover", "Research. Their anatomy is appalling. I’ve corrected it in pencil, at length."]
    ]],
    bos: ["Boston underneath", [
      ["Charles Shaw, A Topographical and Historical Description of Boston (1817)", "He mentions a tunnel under a house in Lynn Street, in passing, as though every city had one. Every city does."],
      ["Edward G. Porter, Rambles in Old Boston (1887)", "There’s a drawing of a tunnel mouth in here. I know where it is. The drawing is quite good."],
      ["Samuel Adams Drake, Old Landmarks and Historic Personages of Boston (1873)", "Every old house in the North End, and who lived in it, and who died in it. He missed a few."],
      ["Thomas Bridgman, Memorials of the Dead in Boston (1852)", "Copp’s Hill, stone by stone, with the verses. He copied them out by hand. I respect a man who does his own transcription."],
      ["William Whitmore, The Graveyards of Boston (1878)", "Every inscription on Copp’s Hill, numbered. I use it to check who’s still where they’re supposed to be."],
      ["Boston Transit Commission, Annual Report (1897)", "They dug the subway the year Penelope learned to walk. The plans are very handsome. They missed my tunnel by eleven feet."]
    ]],
    fam: ["The family shelf", [
      ["Paracelsus, Archidoxis", "Salt, sulphur, mercury. The Pickmans have been arguing about the proportions for three hundred years."],
      ["Agrippa, Three Books of Occult Philosophy", "Grandmother’s copy. The margins are in two hands, and one of them isn’t hers."],
      ["The Emerald Tablet, in a Latin translation", "As above, so below. Also: as in the parlor, so in the cellar."],
      ["Eliphas Lévi, Dogme et Rituel de la Haute Magie (1856)", "He drew the goat that hangs in there. The family thought he looked like Uncle Ambrose."],
      ["Blavatsky, Isis Unveiled (1877)", "Two volumes of Egypt, India and Tibet, mostly from other people’s books. The family loved it. I loved the footnotes."],
      ["Aleister Crowley, The Book of the Law (1904)", "Cousin Hieronymus went to one of his parties in 1910 and came back with a tattoo and opinions."],
      ["The Key of Solomon, three copies", "They disagree with each other. So do the demons, apparently."],
      ["An ephemeris, annotated", "The planets, year by year. Someone has circled a date. It hasn’t come yet."]
    ]],
    music: ["Music and sheet music", [
      ["Saint-Saëns, Danse macabre", "Death tunes his fiddle in the churchyard at midnight. The xylophone is the bones."],
      ["Mozart, Requiem", "He died writing it. I find that professional."],
      ["Liszt, Totentanz", "Dies Irae, played like a man who meant it."],
      ["Paganini, Caprices", "They said he sold his soul. Have you heard the twenty-fourth? Fair price."],
      ["A folio of tangos, Buenos Aires", "Atticus won’t dance it. I dance it with the coat stand."],
      ["Wagner, Tristan und Isolde", "Four hours. I timed it. I could have done a full dissection and a nap."]
    ]]
  };
  /* where to read them (16 Dec, Marie: "many of these are in the public domain; attach links so people can read them").
     pg = a Project Gutenberg search, ia = an Internet Archive search, imslp = the score on IMSLP. Books still in copyright
     (Roach, Jackson, Crowley) and the ones with no text to read get no link; Sims gets none, on principle. */
  var READ = {"Hannah Woolley, The Queen-like Closet (1670)": ["url", "https://www.gutenberg.org/ebooks/14377"], "Culpeper, The Complete Herbal (1653)": ["url", "https://www.gutenberg.org/ebooks/49513"], "Eliza Smith, The Compleat Housewife (1727)": ["url", "https://www.loc.gov/item/48039324/"], "Hannah Glasse, The Art of Cookery Made Plain and Easy (1747)": ["url", "https://archive.org/details/artofcookerymade00glas"], "Susannah Carter, The Frugal Housewife (Boston, 1772)": ["url", "https://www.loc.gov/item/07035668/"], "Amelia Simmons, American Cookery (Hartford, 1796)": ["url", "https://www.gutenberg.org/ebooks/12815"], "Dr. Kitchiner, The Cook’s Oracle (1817)": ["url", "https://www.gutenberg.org/ebooks/28681"], "Mary Randolph, The Virginia House-Wife (1824)": ["url", "https://www.gutenberg.org/ebooks/12519"], "Lydia Maria Child, The Frugal Housewife (Boston, 1829)": ["url", "https://www.gutenberg.org/ebooks/13493"], "Eliza Acton, Modern Cookery for Private Families (1845)": ["url", "https://www.gutenberg.org/ebooks/72482"], "Gray, Anatomy (1858), the kitchen copy": ["url", "https://archive.org/details/anatomydescripti1858gray"], "Mrs. Beeton, The Book of Household Management (1861)": ["url", "https://www.gutenberg.org/ebooks/10136"], "Malinda Russell, A Domestic Cook Book (1866)": ["url", "https://catalog.hathitrust.org/Record/004747129"], "Maria Parloa, Miss Parloa’s New Cook Book (1880)": ["url", "https://www.gutenberg.org/ebooks/6745"], "Abby Fisher, What Mrs. Fisher Knows About Old Southern Cooking (1881)": ["url", "https://www.loc.gov/item/08023680/"], "Mrs. D. A. Lincoln, Boston Cook Book (1884)": ["url", "https://archive.org/details/mrslincolnsbost00lincgoog"], "Fannie Farmer, The Boston Cooking-School Cook Book (1896)": ["url", "https://www.gutenberg.org/ebooks/65061"], "Vesalius, De humani corporis fabrica (1543)": ["ia", "vesalius fabrica 1543"], "Gray, Anatomy, Descriptive and Surgical (1858)": ["pg", "gray anatomy descriptive surgical"], "John Hunter, A Treatise on the Blood (1794)": ["ia", "john hunter treatise on the blood inflammation gun-shot wounds"], "Semmelweis, The Etiology of Childbed Fever (1861)": ["ia", "semmelweis aetiologie begriff prophylaxis kindbettfiebers"], "Elizabeth Blackwell, Pioneer Work in Opening the Medical Profession to Women": ["pg", "pioneer work opening medical profession women blackwell"], "Harriot Hunt, Glances and Glimpses (1856)": ["ia", "harriot hunt glances and glimpses"], "Holmes, The Contagiousness of Puerperal Fever (1843)": ["ia", "holmes contagiousness of puerperal fever"], "Burton, The Anatomy of Melancholy": ["pg", "anatomy of melancholy burton"], "Darwin, On the Origin of Species": ["pg", "origin of species darwin"], "Mary Shelley, Frankenstein (1818)": ["pg", "frankenstein shelley"], "Edgar Allan Poe, Tales": ["pg", "poe tales"], "Hawthorne, Rappaccini’s Daughter": ["pg", "rappaccini's daughter hawthorne"], "Le Fanu, Carmilla": ["pg", "carmilla le fanu"], "Stevenson, The Body Snatcher and Jekyll and Hyde": ["pg", "stevenson jekyll hyde body snatcher"], "Gilman, The Yellow Wallpaper": ["pg", "yellow wallpaper gilman"], "Machen, The Great God Pan": ["pg", "great god pan machen"], "Stoker, Dracula (1897)": ["pg", "dracula stoker"], "Lovecraft, Pickman’s Model": ["pg", "lovecraft pickman's model"], "Poe, The Raven and other poems": ["pg", "raven poe poems"], "Emily Dickinson, Poems (1890)": ["pg", "poems emily dickinson"], "Christina Rossetti, Goblin Market": ["pg", "goblin market rossetti"], "Byron, Darkness, and Shelley, Ozymandias": ["pg", "byron poetical works"], "Bram Stoker, The Lady of the Shroud": ["pg", "lady of the shroud stoker"], "H. Rider Haggard, She": ["pg", "she haggard"], "Gaston Leroux, The Phantom of the Opera": ["pg", "phantom of the opera leroux"], "Fouqué, Undine": ["pg", "undine fouque"], "Madame de Villeneuve, La Belle et la Bête": ["ia", "villeneuve la belle et la bete"], "Varney the Vampire": ["pg", "varney the vampire"], "Sweeney Todd, The String of Pearls": ["pg", "string of pearls sweeney todd"], "Matthew Lewis, The Monk": ["pg", "the monk lewis"], "Mary Elizabeth Braddon, Lady Audley’s Secret": ["pg", "lady audley's secret braddon"], "Wilkie Collins, The Woman in White": ["pg", "woman in white collins"], "Marie Corelli, The Sorrows of Satan": ["pg", "sorrows of satan corelli"], "Paracelsus, Archidoxis": ["ia", "paracelsus archidoxis"], "Agrippa, Three Books of Occult Philosophy": ["ia", "agrippa three books of occult philosophy"], "The Emerald Tablet, in a Latin translation": ["ia", "tabula smaragdina emerald tablet"], "Eliphas Lévi, Dogme et Rituel de la Haute Magie (1856)": ["ia", "eliphas levi dogme et rituel de la haute magie"], "Blavatsky, Isis Unveiled (1877)": ["pg", "isis unveiled blavatsky"], "The Key of Solomon, three copies": ["ia", "key of solomon mathers 1889"], "Saint-Saëns, Danse macabre": ["imslp", "Danse macabre, Op.40 (Saint-Saëns, Camille)"], "Mozart, Requiem": ["imslp", "Requiem in D minor, K.626 (Mozart, Wolfgang Amadeus)"], "Liszt, Totentanz": ["imslp", "Totentanz, S.126 (Liszt, Franz)"], "Paganini, Caprices": ["imslp", "24 Caprices for Solo Violin, Op.1 (Paganini, Niccolò)"], "Wagner, Tristan und Isolde": ["imslp", "Tristan und Isolde, WWV 90 (Wagner, Richard)"], "Charlotte Brontë, Jane Eyre (1847)": ["pg", "jane eyre bronte"], "Hawthorne, The House of the Seven Gables (1851)": ["pg", "house of the seven gables hawthorne"], "Goethe, Faust (1808)": ["pg", "goethe faust"], "Marlowe, Doctor Faustus (1604)": ["pg", "marlowe doctor faustus"], "Poe, The Facts in the Case of M. Valdemar (1845)": ["pg", "poe works volume 2 valdemar"], "Poe, The Premature Burial (1844)": ["pg", "poe premature burial"], "Charles Shaw, A Topographical and Historical Description of Boston (1817)": ["ia", "topographical and historical description of boston shaw 1817"], "Edward G. Porter, Rambles in Old Boston (1887)": ["ia", "rambles in old boston porter"], "Samuel Adams Drake, Old Landmarks and Historic Personages of Boston (1873)": ["ia", "old landmarks and historic personages of boston drake"], "Thomas Bridgman, Memorials of the Dead in Boston (1852)": ["ia", "memorials of the dead in boston bridgman"], "William Whitmore, The Graveyards of Boston (1878)": ["ia", "graveyards of boston whitmore"], "Boston Transit Commission, Annual Report (1897)": ["ia", "boston transit commission annual report"]};
  var NOLEND = ['Not mine to share. You’ll have to look this one up on your own; I don’t have the right to hand it round.', 'My personal collection. I don’t lend. Find your own copy; you should have to do a little work towards your education.',
    'Not for lending. If you want it, go and find it. A little effort is good for the soul, and the soul is good for very little else.',
    'Mine. I don’t lend books; they come back with pressed flowers in them, or don’t come back. Hunt one down yourself.'];
  function readLink(title) {
    var r = READ[title];
    if (!r && /Sims/.test(title)) return '';
    if (!r) return ' <i class="ps-read ps-nolend">' + NOLEND[title.length % NOLEND.length] + '</i>';   // 16 Dec (Marie): the ones with no free copy
    var u = r[0] === 'url' ? r[1] : r[0] === 'pg' ? 'https://www.gutenberg.org/ebooks/search/?query=' + encodeURIComponent(r[1]) : r[0] === 'ia' ? 'https://archive.org/search?query=' + encodeURIComponent(r[1]) + '&sin=TXT'
      : 'https://imslp.org/wiki/' + encodeURIComponent(r[1].replace(/ /g, '_'));
    var w = r[0] === 'url' ? 'Read it free at ' + (/gutenberg/.test(u) ? 'Project Gutenberg' : /hathi/.test(u) ? 'HathiTrust' : /loc\.gov/.test(u) ? 'the Library of Congress' : 'the Internet Archive') : r[0] === 'pg' ? 'Read it free at Project Gutenberg' : r[0] === 'ia' ? 'Read it free at the Internet Archive' : 'The score, free at IMSLP';
    return ' <a class="ps-read" href="' + u + '" target="_blank" rel="noopener">' + w + ' &#8599;</a>';
  }
  var SETS = {
    /* 22 Dec 2026 (Marie): every book in the Gothic and lore notes on every bookcase in the house, linked where it's free to read */
    study:    ["Petunia’s bookcase", ["anat", "goth", "poet", "bos", "basket"], true],
    library:  ["The library shelves", ["anat", "goth", "poet", "newer", "bos", "music", "basket"], true],
    occult:   ["The family library", ["fam", "goth", "bos"], false],
    private:  ["By Petunia’s bed", ["goth", "newer", "poet", "bos", "basket"], false],
    kitchen:  ["The cookbooks", ["cookold", "cookhers", "cooknew"], false],
    penelope: ["Penelope’s shelf", ["bos", "goth"], false]
  };
  var told = {};
  /* Marie, 16 Dec: Sims's book has a note in Petunia's hand that you see before you look through the shelves. */
  var SIMS = '<div class="ps-sims"><p class="ps-pin">A note, pinned to the shelf edge, in Petunia’s hand:</p>' +
    '<p>J. Marion Sims. What he did was torture, in its essence, done in the name of science. That it was done to women, in gynaecology, makes it more frightening still.</p>' +
    '<p>His book faces the wall. I keep it so I remember.</p><p class="ps-sig">P. P.</p></div>';
  function open(which) {
    var G = window.PeculiariumGames; if (!G || !G.show) return;
    var simsSet = (SETS[which] || SETS.study)[1].indexOf('anat') >= 0, seen = false; try { seen = localStorage.getItem('pec-sims-note') === '1'; } catch (e) {}
    if (simsSet && !seen) {
      var n0 = G.show('<h2>Before you look</h2>' + SIMS + '<div class="pg-btns"><button type="button" class="pg-btn" data-a="go">Go on to the shelves</button></div>', 'A note from Petunia');
      n0.querySelector('[data-a="go"]').addEventListener('click', function () { try { localStorage.setItem('pec-sims-note', '1'); } catch (e) {} open(which); });
      return;
    }
    var s = SETS[which] || SETS.study, e = G.esc, n = 0;
    var html = "<h2>" + e(s[0]) + '</h2><p class="pg-sub">Tap a book to hear what she thinks of it.</p>' +
      s[1].map(function (k) { var sec = B[k];
        return '<h3>' + e(sec[0]) + '</h3><div class="ps-shelf">' + sec[1].map(function (b) { var i = n++;
          return '<button type="button" class="ps-book" data-i="' + i + '"><b>' + e(b[0]) + '</b><span hidden>' + e(b[1]) + readLink(b[0]) + "</span></button>"; }).join("") + "</div>"; }).join("") +
      (simsSet ? '<details class="ps-simsre"><summary>Petunia’s note about Sims</summary>' + SIMS + '</details>' : '') +
      (s[2] ? '<p class="ps-note"><button type="button" class="ps-behind">One book on the bottom shelf sits a little proud of the rest</button><span hidden>Behind it: a bundle of letters, tied in black ribbon. The hand is not hers. “Don’t,” she says, from somewhere. “Put them back.” You put them back.</span></p>' : "");
    var w = G.show(html, s[0]);
    Array.prototype.forEach.call(w.querySelectorAll(".ps-book, .ps-behind"), function (b) { b.addEventListener("click", function () {
      var sp = b.querySelector("span") || b.nextElementSibling; sp.hidden = !sp.hidden; b.classList.toggle("on", !sp.hidden);
    }); });
  }
  var css = document.createElement("style");
  css.textContent = ".ps-read{display:block;margin-top:.35rem;color:#6e2a24;font-style:italic;text-decoration:underline}.ps-shelf{display:grid;gap:.35rem}.ps-book,.ps-behind{text-align:left;font:inherit;cursor:pointer;background:rgba(255,255,255,.3);border:1px solid rgba(120,80,40,.4);border-left:6px solid #6e2a24;border-radius:2px;padding:.45rem .6rem;color:inherit}" +
    ".ps-book b{font-weight:600}.ps-book span,.ps-note span{display:block;margin-top:.3rem;font-style:italic;color:#4a2a14}.ps-shelf .ps-book:nth-child(3n+2){border-left-color:#3d5a6e}.ps-shelf .ps-book:nth-child(3n){border-left-color:#3e4a2a}" +
    ".ps-note{margin-top:1rem}.ps-note span{margin-top:.5rem}" +
    ".ps-sims{background:#f6efd8;border:1px solid #b8a070;box-shadow:2px 3px 8px rgba(0,0,0,.25);padding:.8rem 1rem;transform:rotate(-.6deg);font-style:italic;color:#3a2412}.ps-sims p{margin:.4rem 0}.ps-pin{font-style:normal;font-size:.85em;color:#6e2a24}.ps-sig{text-align:right}" +
    ".ps-simsre{margin-top:1rem}.ps-simsre summary{cursor:pointer;color:#6e2a24}";
  document.head.appendChild(css);
  /* ---------- potions you can use (16 Dec, Marie: "potions lying around should be usable as well").
     Tap one, read the label, sip or leave it. A sip does something small for about twenty seconds: the light changes,
     the sound goes odd, and Petunia has something to say. Nothing lasts; nothing is lost. Calm mode: a tint, no swimming. */
  var POT = {
    nightshade: ['Nightshade cordial', '#9548ff', 'Belladonna, a drop. Your pupils go wide as coins and the room gets very beautiful and slightly too bright.', 'dilate', 220],
    donot:      ['Labelled only “DO NOT”', '#86e04f', 'You did. Everything hums. The paint on the walls breathes, just a little, in and out.', 'breathe', 110],
    laudanum:   ['Rose and laudanum', '#ff5fa5', 'A lady’s restorative. The edges of the world go soft and pink, and you’re suddenly not in any hurry at all.', 'drowse', 330],
    prussian:   ['Prussian blue', '#3c86ff', 'It tastes of cold metal and a winter night. Your ears ring, very prettily, in B flat.', 'chill', 466],
    wake:       ['One to wake', '#ffb030', 'Coca leaf and coffee and something from a sailor. Your heart taps along like a telegraph.', 'jitter', 880],
    sleep:      ['One to sleep', '#4a5aa8', 'Valerian and poppy. The lamps blur into little moons.', 'drowse', 196],
    forget:     ['One to forget', '#9aa0a8', 'Lethe water, allegedly. You forget what you were doing. So does the room, for a moment: it goes grey.', 'grey', 262],
    tonic:      ['A green tonic, from the glasshouse', '#4fb06a', 'Mostly wormwood. A green fairy sits on the rim of your eye for a while and comments on everything.', 'breathe', 349],
    bathoil:    ['Rose and lavender bath oil', '#e8a0c0', 'Not for drinking, strictly, but you’ve had a sniff and your shoulders come down from round your ears.', 'drowse', 294],
    /* the bar cart (16 Dec, Marie: "very Victorian drinks like port and amontillado and unusual spirits, straight up ethanol,
       Petunia's special concoctions, absinthe"), and the Society's decanter */
    port:       ['Port, from the crystal decanter', '#7a1030', 'Tawny and sweet. You pass it to the left, always, or Atticus clears his throat until you do.', 'drowse', 220],
    amontillado:['Amontillado', '#c89040', 'Dry, nutty, pale gold. Petunia watches you drink it, smiling, and mentions that the cellar has a niche that needs bricking up. A joke. Probably.', 'breathe', 262],
    madeira:    ['Madeira, a hundred years old', '#a0582a', 'It crossed the equator twice in a ship’s hold to taste like this. Burnt sugar and old wood.', 'drowse', 247],
    absinthe:   ['Absinthe, louched', '#7ad070', 'Water drips through the sugar on the slotted spoon and the green goes cloudy, like a ghost coming in. The green fairy perches on the rim of your eye.', 'breathe', 330],
    gin:        ['Old Tom gin, from the stone bottle', '#d8e0e8', 'Mother’s ruin, slightly sweetened. Juniper, and a faint smell of the docks.', 'chill', 392],
    cherry:     ['Cherry brandy', '#b01838', 'Dark and sweet. Little stones at the bottom, which Petunia says contain a very small amount of cyanide, like all the best things.', 'drowse', 294],
    chartreuse: ['Chartreuse', '#9adf40', 'A hundred and thirty herbs, and only two monks know which. It tastes of a monastery garden on fire.', 'dilate', 349],
    reviver:    ['A Corpse Reviver', '#d8a060', 'Brandy, vermouth and something from a dropper. Your heart gives two hard knocks, like a fist on a coffin lid, and you sit up very straight.', 'jitter', 440],
    resurrect:  ['The Resurrectionist (her own)', '#5a0a20', 'Port, black cherry, a pinch of graveyard earth from Copp’s Hill (washed, she says). You feel dug up, in the nicest way.', 'breathe', 196],
    dust:       ['Graveyard Dust punch (her own)', '#7a6a8a', 'Violet, blackberry and smoke. It tastes like an October evening that knows something about you.', 'grey', 233],
    ethanol:    ['Spirits of wine, 190 proof', '#e8f0f0', 'Pure ethanol, for the specimen jars.', 'chill', 523]
  };
  /* Marie, 16 Dec: Petunia keeps dangerous things about, but she won't let you drink them. She snatches them out of your hand
     and they vanish (for the rest of the day). The safe ones give a boost the games can use later (pec-boosts). */
  var DANGER = { ethanol: 'That’s for the specimens, not for you. You’d go blind, and then you’d be one. Give it here.', nightshade: 'Not that one. Belladonna. Give it here.', donot: 'It says DO NOT. In capitals. I wrote it. Hand it over.', laudanum: 'Laudanum is not a restorative, whatever the label says. I wrote the label. Mine.' };
  var BOOST = { reviver: ['energy', 'Energy'], port: ['calm', 'Calm'], amontillado: ['resolve', 'Steadiness'], madeira: ['rest', 'Rest'], absinthe: ['vitality', 'Vitality'], gin: ['resolve', 'Steadiness'], cherry: ['calm', 'Calm'], chartreuse: ['vitality', 'Vitality'], resurrect: ['energy', 'Energy'], dust: ['calm', 'Calm'], prussian: ['resolve', 'Steadiness'], wake: ['energy', 'Energy: you’ll need less rest for a while'], sleep: ['rest', 'Rest: you feel as if you slept a whole night'], forget: ['calm', 'Calm'], tonic: ['vitality', 'Vitality'], bathoil: ['rest', 'Rest'] };
  function boost(id) {
    var b = BOOST[id]; if (!b) return '';
    try { var o = JSON.parse(localStorage.getItem('pec-boosts') || '{}'); o[b[0]] = { n: ((o[b[0]] || {}).n || 0) + 1, at: Date.now() }; localStorage.setItem('pec-boosts', JSON.stringify(o)); } catch (e) {}
    return b[1];
  }
  function snatched(id) { try { return localStorage.getItem('pec-snatch-' + id) === String(Math.floor(Date.now() / 864e5)); } catch (e) { return false; } }
  var vfx = null, vT = 0;
  function sip(id) {
    var p = POT[id] || POT.tonic, html = document.documentElement, calm = html.classList.contains('calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
    clearTimeout(vT); if (vfx) vfx.remove();
    vfx = document.createElement('div'); vfx.className = 'pv-fx pv-' + p[3] + (calm ? ' calm' : ''); vfx.style.setProperty('--pv', p[1]); document.body.appendChild(vfx);
    
    try { var AC = window.AudioContext || window.webkitAudioContext, ac = new AC(), o = ac.createOscillator(), g = ac.createGain(); o.frequency.value = p[4]; o.type = 'sine';
      g.gain.setValueAtTime(0, ac.currentTime); g.gain.linearRampToValueAtTime(.03, ac.currentTime + 1.5); g.gain.linearRampToValueAtTime(0, ac.currentTime + 14);
      o.connect(g); g.connect(ac.destination); o.start(); o.stop(ac.currentTime + 15); } catch (e) {}
    vT = setTimeout(function () { if (vfx) { vfx.classList.add('off'); var v = vfx; setTimeout(function () { v.remove(); }, 1500); vfx = null; }
      if (window.PeculiariumSay) window.PeculiariumSay('It wears off. They always do. Mostly.'); }, 20000);
    try { var n = +(localStorage.getItem('pec-sips') || 0) + 1; localStorage.setItem('pec-sips', n); } catch (e) {}
    return p[2];
  }
  function potion(id, where, el) {
    var G = window.PeculiariumGames, p = POT[id] || POT.tonic; if (!G || !G.show) { if (window.PeculiariumSay) window.PeculiariumSay(where || p[0]); return; }
    if (DANGER[id]) {
      var w0 = G.show('<h2>' + G.esc(p[0]) + '</h2><p class="pg-sub">' + G.esc(where || '') + '</p><div class="pv-bottle" style="--pv:' + p[1] + '"></div>' +
        '<div class="pg-btns"><button type="button" class="pg-btn" data-a="sip">Take a sip</button><button type="button" class="pg-btn ghost" data-a="no">Put it back</button></div>', p[0]);
      w0.querySelector('[data-a="sip"]').addEventListener('click', function () {
        var bt = w0.querySelector('.pv-bottle'); bt.classList.add('pv-snatch');
        setTimeout(function () { G.close(); if (el) el.style.display = 'none'; try { localStorage.setItem('pec-snatch-' + id, String(Math.floor(Date.now() / 864e5))); } catch (e) {} if (window.PeculiariumSay) window.PeculiariumSay(DANGER[id]); }, 700);
      });
      w0.querySelector('[data-a="no"]').addEventListener('click', function () { G.close(); });
      return;
    }
    var w = G.show('<h2>' + G.esc(p[0]) + '</h2><p class="pg-sub">' + G.esc(where || 'A little bottle, still corked.') + '</p><div class="pv-bottle" style="--pv:' + p[1] + '"></div>' +
      '<div class="pg-btns"><button type="button" class="pg-btn" data-a="sip">Take a sip</button><button type="button" class="pg-btn ghost" data-a="no">Put it back</button></div>', p[0]);
    w.querySelector('[data-a="sip"]').addEventListener('click', function () { var t = sip(id), bo = boost(id); G.close(); if (window.PeculiariumSay) window.PeculiariumSay(t + (bo ? ' [' + bo + ']' : '')); });
    w.querySelector('[data-a="no"]').addEventListener('click', function () { G.close(); });
  }
  css.textContent += '.pv-fx{position:fixed;inset:0;z-index:9000;pointer-events:none;background:radial-gradient(circle at 50% 50%,transparent 35%,var(--pv) 140%);mix-blend-mode:screen;opacity:0;animation:pvIn 1.5s ease forwards}' +
    '.pv-fx.off{animation:pvOut 1.5s ease forwards}@keyframes pvIn{to{opacity:.55}}@keyframes pvOut{from{opacity:.55}to{opacity:0}}' +
    '.pv-dilate{backdrop-filter:brightness(1.18) saturate(1.5)}.pv-grey{backdrop-filter:grayscale(.9)}.pv-chill{backdrop-filter:hue-rotate(-14deg) saturate(.8)}.pv-drowse{backdrop-filter:blur(.8px) saturate(.9)}' +
    '.pv-breathe:not(.calm){animation:pvIn 1.5s ease forwards,pvBreathe 5s ease-in-out 1.5s infinite}@keyframes pvBreathe{0%,100%{opacity:.55}50%{opacity:.25}}' +
    '.pv-jitter{backdrop-filter:contrast(1.1) saturate(1.2)}.pv-jitter:not(.calm){animation:pvIn 1.5s ease forwards,pvJit .9s steps(2) 1.5s infinite}@keyframes pvJit{0%,100%{opacity:.55}50%{opacity:.4}}' +
    '.ps-book [hidden],.ps-note [hidden]{display:none!important}' +
    '.pv-bottle{width:70px;height:110px;margin:2.4rem auto 1rem;border-radius:10px 10px 22px 22px;background:linear-gradient(90deg,rgba(255,255,255,.35),transparent 40%),var(--pv);box-shadow:0 0 30px var(--pv),inset 0 -20px 30px rgba(0,0,0,.3);position:relative}' +
    '.pv-snatch{animation:pvSnatch .7s ease-in forwards}@keyframes pvSnatch{30%{transform:translate(10px,-6px) rotate(8deg)}100%{transform:translate(260px,-200px) rotate(40deg) scale(.4);opacity:0}}' +
    '.pv-boost{display:inline-block;margin-left:.4em;padding:0 .4em;border-radius:3px;background:#3e4a2a;color:#f3ead0;font-style:normal;font-size:.85em}' +
    '.pv-bottle::before{content:"";position:absolute;left:24px;top:-26px;width:22px;height:28px;background:#8a5a32;border-radius:3px}';
  window.PeculiariumShelves = { open: open, books: B, potion: potion, sip: sip, snatched: snatched };
  window.PeculiariumPotion = potion;
})();
