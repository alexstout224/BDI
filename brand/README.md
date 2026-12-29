# Big Dam Invitational brand

There were no written brand guidelines before this file. Everything here is taken from what the site already does (`index.html`), plus what we learned putting the logo on a hat in December 2026. The site is the source of truth: if its colors, type or logo change, update this file to match.

Lines marked **Suggested** are new rules proposed here, not something the site already does.

## Files in this folder

| File | What it is |
| --- | --- |
| `logo.svg` | The logo exactly as it appears in the site header, on its navy background. 900 x 240. |
| `logo-transparent.svg` | The same logo with no background, for placing on other dark surfaces. |
| `logo-hat.svg` | The simplified mark drawn for embroidery: thicker lines, solid towers, 5 colors. No background. |
| `logo.png`, `logo-hat.png` | Previews of the two versions on navy. |

## Name

- Full name: **Big Dam Invitational**. Short form: **BDI**.
- Tagline: **Best Ball Tournament**.
- Platform line: **Hosted on Sleeper**.
- In headers and labels the name is typed in all caps with wide letter spacing: BIG DAM INVITATIONAL.

## The logo

The logo is a dam that reads like a bridge. It has a curved deck, a row of spillway gates with water pouring out, two towers in the middle and a gold football goalpost at each end.

### Anatomy

Coordinates are in the logo's own 900-unit drawing space (before it is scaled into the 900 x 240 frame).

| Part | Color | Shape |
| --- | --- | --- |
| Deck | concrete #F2EDE3 over a muted #C3B7A0 shadow | One thick curved bar (13 units). Flat across the middle, sweeping down to the ground at both ends. |
| Top rail | muted #C3B7A0 | Thin line (3 units) above the flat part of the deck. |
| Posts | concrete #F2EDE3 | 14 vertical posts under the deck, 16 units wide. |
| Wing supports | muted #C3B7A0 | 3 stepped struts under each sloped end, plus a ground line on each side. |
| Gate wall | muted #C3B7A0 | The stone band the gates sit in, with a thin lintel over each gate. |
| Gates | spill-in #2F5E85 | 7 openings, with a dark #1B2E42 shadow line across each one. |
| Spillways | spill-out #4A7CA6 | 7 flared shapes of falling water, each with two streak #6E9CC2 highlights. |
| Towers | concrete #F2EDE3 | Two 3-tier stepped towers on the middle of the deck, drawn as thin outlines (3.5 units). |
| Goalposts | gold #E0A83C | One at each end of the flat deck. Upright, crossbar and two arms, all about 6 to 7 units thick. Gold appears nowhere else in the logo. |
| Ripples | white water #7FA8C9 | One short rounded line under each spillway. |
| Long water lines | tail #3E6B94 | 3 long rounded lines along the bottom. |

### How the site uses it

- The frame is 900 x 240 (3.75 : 1) on the ground navy #142334. The mark sits inside at 0.867 scale, offset 60 across and 4 down.
- In the header it's centered at up to 480 px wide.

### Rules

- Keep it on navy. It was drawn for a dark background, and the cream parts disappear on light ones.
- Don't stretch it, recolor parts or move pieces around. Keep gold for the goalposts only.
- **Suggested:** leave clear space around it at least as tall as a goalpost.
- **Suggested:** use the full logo only at 360 px wide or larger on screens. Below that the rail and tower outlines drop under 1 px. For smaller uses (icons, avatars, badges) start from `logo-hat.svg`.

## The hat mark (simplified logo)

This version was redrawn so it can be embroidered. Compared with the full logo:

- shorter deck ends, with no wing supports or ground lines
- solid stepped towers instead of outlines
- thicker goalposts, ripples and water lines
- no top rail, gate shadow lines or spillway highlights
- 5 colors: concrete, muted, gold, spill-out blue and white water

At 4.41 x 1.68 inches on a cap, its thinnest line is 1.6 mm, which stitches solid. Use it anywhere the logo has to be small, stitched or printed on merch.

## Colors

These are the CSS variables at the top of `index.html`.

| Name | Hex | Where it's used |
| --- | --- | --- |
| ground | #142334 | Page background and logo background. |
| ground-well | #0f1b29 | Sticky title bar and darker wells such as stat boxes and modal headers. |
| ground-up | #1a2d40 | Hover rows and raised panels such as the playoff rounds. |
| concrete | #F2EDE3 | Main text; the logo's deck, posts and towers. |
| muted | #C3B7A0 | Secondary text, labels and table headers (the most-used color on the site); the logo's stonework. |
| gold | #E0A83C | Tagline, active nav underline, buttons, highlights and the goalposts. In data it means a hit or a good result. |
| spill-in | #2F5E85 | League 1 badge, below-median bars; the logo's gates. |
| spill-out | #4A7CA6 | The edge bar on playoff rounds and small markers; the logo's spillways. |
| streak | #6E9CC2 | The logo's spillway highlights. |
| white water | #7FA8C9 | The logo's ripples. In data, light blue means a miss. |
| tail | #3E6B94 | The logo's long water lines. |
| shadow | #1B2E42 | The logo's gate shadow lines. |
| red | #c0544e | Only the LIVE banner. |

The League 2 badge is gold at 35% behind gold text.

**Color rules:** gold means good and light blue means missed. Don't use green or red for results. Red is only for LIVE.

## Type

- **Typeface:** Helvetica Neue, falling back to Helvetica and then Arial. Nearly everything is bold.
- **Labels and headings** are typed in all caps (not converted by CSS) with wide letter spacing.
- **Team and player names** keep their normal case, with no extra spacing. Never shorten them.
- **Corners** are almost square (2 px radius).

| Element | Size | Weight | Letter spacing | Color |
| --- | --- | --- | --- | --- |
| Site title, BIG DAM INVITATIONAL | 16 px | bold | 0.12em | concrete |
| Tagline, BEST BALL TOURNAMENT | 9 px | 600 | 0.22em | gold |
| Eyebrow, HOSTED ON SLEEPER | 9 px | bold | 0.24em | concrete at 45%, with hairline rules each side |
| Nav links | 12 px | bold | 0.18em | muted, turning concrete with a gold underline when active |
| Section heading | 22 px | bold | 0.14em | concrete |
| Section subhead | 14 px | bold | 0.10em | muted at 70% |
| Table headers | 11 px | bold | 0.14em | muted |

## Voice

These are the rules the site and the season recap follow.

- No emojis.
- Never shorten team names.
- Show odds as American odds (+240, −150, EVEN), never as percentages.
- Gold for good results, light blue for misses. No green or red.
- Recap write-ups talk about teams in the third person. Award captions talk to the team directly ("your first-round pick…").
- Lighthearted and willing to roast, but not every line needs a punchline.

## Merch notes

These come from the hat mockups in December 2026.

- **Embroidery limits:** a satin stitch needs about 1 mm to lie solid, and anything under 0.5 mm drops out. A structured cap front takes at most about 4.5 x 2.25 inches. Keep letters at least about 5 mm (0.2 in) tall.
- **The full logo doesn't embroider.** At 4.5 inches wide its thinnest lines are 0.4 mm, the goalposts 0.8 mm, and it needs 10 thread colors. Use the hat mark instead, or a woven or printed patch, which keeps every detail.
- **Champion cap options (text only), none picked yet:**
  - A. Clubhouse: "BIG DAM INVITATIONAL" in Crimson Text caps, a gold "Champion" in Crimson Text bold italic, then "2026" between two short rules. About 3.9 x 1.9 in.
  - B. Locker room: "BIG DAM" in Anton, cream, with "2026 CHAMPION" in gold under it. About 4.3 x 1.6 in.
  - C. Site wordmark: "BDI" in Helvetica Neue bold, a gold rule, then "2026 CHAMPION" in gold. About 3.6 x 1.7 in.
  - D. Dad hat: one line, "BIG DAM CHAMPION", Helvetica Neue bold in cream. About 3.9 in wide.
- The mockups are on a design canvas in Claude: https://claude.ai/artifact/AEPHsBgY8yamieVkkxGY2m (private to the owner's account).

## Badge: starting points

A badge version (patch, icon or round mark) hasn't been designed yet. Things to carry into it:

- **What makes it ours:** the gold goalposts, the curved deck and the row of gates with water. The towers and rail can go.
- **Start from `logo-hat.svg`** if the badge will be small, stitched or printed, so nothing drops below about 1 mm.
- **Shapes to try:** a circle with the name around the edge, a shield, or a rounded-rectangle patch.
- **Text to try:** BIG DAM INVITATIONAL, BEST BALL TOURNAMENT and a year. The founding year isn't recorded anywhere yet; the site itself started in August 2026.
- Keep the navy ground and use gold sparingly.
