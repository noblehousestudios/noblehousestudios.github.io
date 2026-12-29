# Adding a game to the shelf

Each game on the site is a cardboard box from about 1997, with artwork from now. The shelf is built from `boxes/games.json`, so a new game needs an entry there, a folder of pictures and one command. The shelf, the price label, the list under it and the links follow from that. Four boxes fit in a row on a wide window and two on a phone; more games start a new row.

## Steps

1. **Pictures.** Make `boxes/<slug>/` with
   - `cover.jpg`, 1280 by 1600. Keep the top fifth quiet for the title, and expect badges over the bottom fifth.
   - `shot-1.jpg` to `shot-4.jpg`, 16:9, about 960 wide. Real screenshots of the game.
   - `logo.svg`, only if the game has a drawn title of its own.
2. **Words.** Copy an entry in `boxes/games.json` and change every field. The table below says what each one is. Only claim what the game does today.
3. **Print the box.** `npm install --no-save playwright && node art/boxes.mjs <slug>`. This lays out the six sides from `art/box.html`, saves them as `front`, `back`, `left`, `right`, `top` and `bottom.webp`, with half-size copies for the shelf, rewrites the list in `index.html`, and takes the picture of the shelf that shows while the real one loads. It stops if a picture is missing or the text on the back is too long.
4. **Look at it.** `python3 -m http.server` and open <http://localhost:8000>. Pick the box up and turn it over. Check a phone width too.
5. **The rest.** Add the game to the table in `README.md` and to the two descriptions at the top of `index.html`.

| Field | What it is |
|---|---|
| `slug`, `title`, `url` | Folder name, name, and where the Play button goes |
| `about`, `note` | The text and the small print in the list under the shelf |
| `box.font` | A font declared at the top of `art/box.html`. Add the file to `art/fonts` and its license to `LICENSES.txt` |
| `box.lines`, `fill`, `edge` | The title as it breaks on the front, its gradient and its outline. Or `logo` with the name of a drawing, and `logoWidth` for its width on the front |
| `box.paper`, `shade`, `accent`, `ink` | Card color, its darker end, the trim, and the text |
| `box.focus` | Which part of the cover shows on the spines |
| `box.genre`, `tagline`, `headline`, `pitch` | Front corner, front line, back headline, back text |
| `box.features`, `players` | Four bullet points and a fifth for the number of players |
| `box.shots` | Captions, in the order of the pictures |
| `box.needs` | System requirements, true and in the style of the time |

## The prompt

Paste this to Claude with the two blanks filled in.

> Add **[game]** to the game shelf in `noblehousestudios.github.io`. It is played at **[address]** and its code is in **[repository]**. Follow `ADDING-A-GAME.md`.
>
> The box is an authentic PC big box from 1994 to 1999 with the cover art of a major release from this year. That contrast is the point.
>
> **Cover art.** Contemporary, cinematic and specific to this game: one clear subject, a detailed place, dramatic light, rich color, and a story you can read in a second. Build it from the game's own models and setting. The scenes in `art/covers` show how, with Blender from Python; `studio.py` holds the shared parts. Render drafts and look at them before the full size. If I send key art, use that instead.
>
> **Back of the box.** Four real screenshots from the running game, a short description, feature highlights, system requirements in the style of the time, and our branding. Every claim has to be true of the game as it is now.
>
> **Spines, lid and base.** They come from the same cover, colors and title, so check that the title can be read on the spine from the shelf.
>
> **On the shelf.** Click to pick it up, drag to turn it in any direction, scroll or pinch to zoom, click again to put it back. Look at all six sides at a desktop and a phone size, and confirm that the Play button goes to the right place. The boxes that are already there must not change.

## How the cover scenes are run

```sh
pip install bpy==5.3.1 pillow numpy             # Python 3.13
python3 art/covers/deep-well.py --draft         # a small one in /tmp/w, in under a minute
python3 art/covers/deep-well.py                 # boxes/deep-well/cover.jpg, about six minutes on four cores
```

They load models from the games' repositories, cloned beside this one. Tame the Skies has no model files, so its rocket is built in the script and the planet behind it is the game's own title screen, passed in with `--backdrop=`.
