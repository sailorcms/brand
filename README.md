# Sailor brand profile

The logo, colours, type, spacing, wave, motion and voice for Sailor (Sailor CMS), in one place. Open `index.html` to see them all, in light and dark, with the animations running. The core ([sailorcms/cms](https://github.com/sailorcms/cms)), the site ([sailorcms.io](https://sailorcms.io)) and anything else with Sailor's name on it use these files rather than redrawing them.

The shapes and colours are the ones already in the product: the emblem from `src/lib/sailor/assets/` in sailorcms/cms, the palette from `src/lib/sailor/styles/sailor.css` there. The wave mark and the horizon come from the marketing site. If one of them changes in the product, rebuild this folder (see [Rebuilding](#rebuilding)).

## Name

- **Sailor** in running text. **Sailor CMS** where it needs to be clear what it is (page titles, the first mention, listings).
- The package and repo are `sailorcms`, lower case, in code only.

## Logo

The emblem is a sail with a smaller jib, sitting on a wave that is its waterline.

| File | Use |
| --- | --- |
| `logo/emblem.svg` | One colour, takes `currentColor`. The jib is the same colour at 60% opacity. For places that already set a text colour. |
| `logo/emblem-light.svg` | On light backgrounds: ink sail, fjord jib. |
| `logo/emblem-dark.svg` | On dark backgrounds: light sail, teal jib. |
| `logo/emblem-tile.svg` | The app icon: the emblem on an ink tile with rounded corners. Favicons, app icons, avatars. |
| `logo/emblem-square.svg` | The tile with square corners, for avatars the platform rounds itself (GitHub, Slack). PNGs at 512 and 1024. |
| `logo/lockup-light.svg`, `logo/lockup-dark.svg` | Emblem plus the name, for headers, the sign-in page, docs, slides. |
| `logo/wordmark.svg` (+ `-light`, `-dark`) | The name on its own, as outlines. |
| `logo/png/` | PNGs: the tile at 16, 32, 48, 180 (Apple touch icon), 192 and 512 px; the emblem at 512; lockups and wordmarks. |

- **Colour:**
  - the sail and its waterline are ink (`#13283d`) on light backgrounds, light (`#e2edf5`) on dark ones;
  - the jib is the one place colour comes in: fjord (`#0b6e7f`) on light backgrounds, teal (`#4ec4d3`) on dark ones.
- **Wordmark type:** Schibsted Grotesk ExtraBold (800), tracking −0.025em. The files are outlines, so no font needs to be installed.
- **Lockup:**
  - the emblem is 1.5 times the name's font size;
  - the gap between them is about 0.4 times the font size;
  - the name's caps are centred on the whole emblem, sail and waterline together.
- **Room around it:** leave at least the jib's width clear on every side.
- **Small sizes:** below 24 px, use the tile, not the bare emblem.
- **Don't:**
  - stretch it, rotate it or add shadows or outlines;
  - put the colour versions on busy photos;
  - recolour the sail in teal;
  - use the wave mark or the horizon as the logo.

## Colours

Light by default, dark when the system asks for it. As CSS custom properties in `colors/tokens.css` (`--sailor-*`), and as JSON in `colors/tokens.json`.

| Role | Light | Dark | Notes |
| --- | --- | --- | --- |
| Background | `#f4f8fb` paper | `#0b1620` navy | The dark base is the admin sidebar's darkest blue |
| Surface | `#ffffff` | `#132638` | Cards, panels |
| Ink | `#13283d` | `#e2edf5` | Text, the sail |
| Muted | `#4d6479` | `#92aabd` | Secondary text |
| Line | `#b9cfdd` | `#22394c` | Borders, rules |
| Primary | `#0b6e7f` fjord | `#087f8f` | Buttons, links |
| Focus, jib | `#0b6e7f` | `#4ec4d3` teal | Focus rings, the jib, the wave mark |
| Wave | `#9cc3d3` | `#2c5068` | The horizon's contour lines |
| Sidebar | `#13283d` | `#0b1620` | The admin's rail |
| Success | `#067748` | `#7bd389` | Published, saved |
| Warning | `#a74d09` | `#e3ae55` | |
| Danger | `#b91f2a` | `#f97066` | |

Teal (`#4ec4d3`) is for dark backgrounds only; on paper it is too pale to read. Use fjord there.

## Type

- **The admin:** Schibsted Grotesk (variable), from `@fontsource-variable/schibsted-grotesk`. The wordmark uses it too.
- **sailorcms.io:** Geist for text and Geist Mono for code (`@fontsource-variable/geist`, `@fontsource-variable/geist-mono`). Headings are tight (around −0.035em) and heavy.
- `type/schibsted-grotesk.woff2` is a copy of the font for `index.html`, under the SIL Open Font License (`type/OFL.txt`); projects should install it from the package.

## Spacing

The admin spaces things in steps of 4, 8, 12, 16, 24, 32 and 48 px, and 2 px inside badges. Space items with a gap on their container, not margins on the items.

## The wave

Sailor's water comes in three kinds, each with its own job. Don't draw a new one; use one of these.

- **The water:** the emblem's waterline. One S-curve per wave, its control points at 30% and 70% of the wave's length and a quarter of that length above and below the line. Everything drawn as the boat's water uses it at its own scale: the emblem, the app tile, the sail loader and the wake.
- **The wave mark:** a single rounded wave with a curl at the end, for eyebrows. It's the sign before a label, not water, so it keeps its own shape.
- **The swells:** long, flat contour lines across the width of a page or header. A texture, never a symbol.

- **Horizon** (`wave/horizon-light.svg`, `wave/horizon-dark.svg`): three long waves with the sail riding the first one, about two thirds across. Under the hero on sailorcms.io. Stretch it to full width with `preserveAspectRatio="none"` and `vector-effect="non-scaling-stroke"` on the lines.
- **Wave mark** (`wave/wave-mark.svg`, plus `-light`/`-dark`): one small wave, 20 × 8. On sailorcms.io it sits before section labels (eyebrows) in place of a dash. To colour it with CSS, use it as a mask:

  ```css
  .eyebrow::before {
    content: '';
    flex: none;
    width: 1.25rem;
    height: 0.5rem;
    background: var(--sailor-jib);
    mask: url('wave-mark.svg') center / contain no-repeat;
  }
  ```

- **In the emblem:** the waterline under the sail, and the curve for all of Sailor's water.

## Motion

Waves move only while something is working (saving, loading, uploading), and stop when it's done. Nothing moves at rest, and `prefers-reduced-motion` turns motion off. So moving water always means "working on it".

There are three moving pieces, each in `motion/` as an animated SVG that works as a plain `<img>`. Each wave drifts by exactly one of its own periods, so the loop has no seam.

| File | In the admin | Use |
| --- | --- | --- |
| `motion/wake.svg` (+ `-light`, `-dark`) | `harbour/WakeLoader.svelte` | **The wake:** two small waves, the back one fainter and slower (0.9 s and 1.4 s). Inside a button or next to a label while an action runs, at text size. `wake.svg` takes `currentColor` when inlined; as an `<img>`, use the light or dark file. |
| `motion/wake-tile.svg` | `WakeLoader` with `tile` | The wake on the ink app tile, paper and teal waves. Where the app icon itself is busy. |
| `motion/sail-loader-light.svg`, `-dark` | `harbour/SailLoader.svelte` | **The sail at anchor:** the emblem stays still and crisp while its waterline rolls past (2.4 s), fading out at both sides. For waiting on a whole page or panel, never inside a button. |
| `motion/header-waves-light.svg`, `-dark` | `harbour/WaveHeader.svelte` | **Header waves while saving:** the two contour lines under a page header drift (1.1 s) in the primary colour. At rest they're still, in the wave colour. Stretch to full width like the horizon. |

- **Pick by size:**
  - something the size of a word or icon gets the wake;
  - a page or panel gets the sail;
  - a whole screen saving shows in its header.
- **Label it:** a loader announces itself (`role="status"` with a label such as "Saving"); the header waves are decoration.

## Social images

`social/og-dark.png` and `social/og-light.png` (1200 × 630, with SVG sources) are for link previews: the lockup, "The template-driven CMS for SvelteKit.", and the horizon's waves along the bottom. The `-nb` versions say "Et maldrevet CMS for SvelteKit." for Norwegian pages. Use the dark ones by default; sailorcms.io does.

## Voice

Notes from writing sailorcms.io, in English and Norwegian:

- **Plain words over metaphors.** Say what happens: "change text and pictures right on the page". Avoid "the editing room behind your website". The sailing theme belongs in small touches like section labels, not in every sentence.
- **Languages:** Sailor supports as many languages as a site needs. Don't write "English and Norwegian" or "two languages" about content. (The admin's own interface comes in English and Norwegian, so that's fine when it's about the admin.)
- **Two audiences:**
  - for teams (business): about their day: editing, undoing, publishing, not waiting for a developer;
  - for developers: about templates, types and their own SvelteKit project.
- **Norwegian:**
  - write it as people speak: "nettside" rather than "nettsted" in headlines, "Alt kan angres" rather than "og kan alltid angre";
  - don't call the CMS "redaksjonen" or "redaksjonsverktøyet";
  - talk to the reader as "du".

## Rebuilding

`source/build.py` writes everything in this folder except this README and `type/OFL.txt`. It needs Python with `fonttools` and `brotli`, plus `rsvg-convert` for the PNGs:

```sh
python3 -m venv /tmp/brandvenv && /tmp/brandvenv/bin/pip install fonttools brotli
/tmp/brandvenv/bin/python source/build.py . \
  ../cms/node_modules/@fontsource-variable/schibsted-grotesk/files/schibsted-grotesk-latin-wght-normal.woff2
```

The colours and shapes are constants at the top of the script. Change them there, and in the product, together.
