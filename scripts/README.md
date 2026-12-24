# Scripts

They draw the images of this profile, in `../assets`. Fonts and icons are embedded in the images: nothing calls a third party.

| Script | Draws | Run from `scripts/` |
| --- | --- | --- |
| `header.py` | `header-dark.svg`, `header-light.svg` | `python header.py <fonts> ../assets` |
| `stack.py` | `stack-dark.svg`, `stack-light.svg` | `python stack.py <react-icons>/si/index.js icons <fonts>/barlow-400.woff2 <TypeSafe icon> ../assets` |
| `phones.py` | `sport-extract*.webp` | `python phones.py <phone screens> ../assets` |
| `game.py` | `moss-and-mayhem*.webp` | `python game.py <game screens> ../assets` |
| `preview.mjs` | Previews of the profile: dark, light, mobile and with less motion | `node preview.mjs <frontend> .. <out dir>` |

- `<fonts>`: Barlow and Barlow Semi Condensed (OFL), in `frontend/src/fonts` of Sport Extract.
- `<react-icons>`: react-icons 4.12.0, for most icons, from Simple Icons (CC0), and for the cup of Java, from Font Awesome Free 6.4.2 (CC BY 4.0). `icons/` holds the icons of Simple Icons 16.35.0 that react-icons lacks.
- `<TypeSafe icon>`: the icon of the TypeSafe site, from which `stack.py` cuts the mark of Jev. It is not in this repository.
- `<phone screens>`: the app on its demo data, 384 x 832 px at a density of 3: `overview.png`, `live.png`, `workout-end.png`, and `gesture/`, one picture per step of a finger moved over the curves.
- `<game screens>`: the game, run locally: `fight.png`, 1280 x 720 px at a density of 2, a fight set up with its debug commands and played by its autopilot; `garden.png`, `tree.png` and `tunnels.png`, 1920 x 1080 px, from its trailer studio.
- `<frontend>`: the frontend of Sport Extract, for `playwright-core` and its Chromium. `preview.mjs` also needs `gh`, signed in: GitHub itself turns the README into HTML.

The Python scripts need Pillow. `frame.py` draws the frame that the phones and the screens of the game share. The gesture on the phone plays once, in about five seconds, then holds still, and a reader who asks for less motion gets a still picture.
