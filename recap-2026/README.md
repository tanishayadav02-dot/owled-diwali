# OWLED · 2026 RECAP (Instagram reel)

32 seconds, 1080×1920. An owl wing loads a VHS tape marked "2026 RECAP" and presses play. The year then runs as 53 half-second clips of Owled's own work, under one film-credits scroll.

## What we took from the reference

| Reference | Ours |
|---|---|
| 0–5.2s: a hand loads a "2026 RECAP" tape and presses PLAY | Same beat, but Owled's crimson owl wing does it, on an OWLED-branded deck |
| 5.2–30.2s: a cut about every 0.47s, on the beat (~127 BPM) | Same cut points, 53 shots from 29 pieces of client work |
| One continuous credits scroll, small white type | Same, larger for phones, in Owled's cream and marigold |
| Generic life credits ("Hope on hard days") | Agency credits: real 2026 numbers plus jokes every client and creative will recognise |
| Ends on a sunset | Confetti, then an OWLED end card |

## The credits

**2026 RECAP** A year we stayed up for · **STARRING** 120+ brands / 200+ creative minds / One very busy owl · **PRODUCED BY** Origin / OWLED Films / HOOC / Snoball · **WRITTEN BY** Briefs that said "make it viral" · **DIRECTED BY** "Just one small change" · **EDITED BY** 1,100 videos a month and final_final_v9.mp4 · **SHOT ON LOCATION** Behind 100+ autos in Bengaluru traffic · **ORIGINAL SOUNDTRACK** "Quick call?" on loop · **INTRODUCING** The Creative Cult as our first acquisition · **BOX OFFICE** 500M+ VIEWS · **SPECIAL THANKS** To the brands who said yes to the weird one / To the creators who said "one more take" / To the team who never said good night · **NOTE** No owls slept during the making of this year · **NEXT CHAPTER** See you in 2027

## Caption

> Roll credits on 2026. 🦉📼
>
> 120+ brands. 1,100 videos a month. 500M+ views. One owl that still hasn't slept.
>
> To everyone who trusted us with a brief, a camera or a 2 am "quick call?": these credits are yours.
>
> Tag who you'd put under "Directed by". See you in 2027.

Shorter option: *Be kind, rewind. 2026, produced by all of you.*

## Where each fact comes from

| Line | Source |
|---|---|
| 500M+ views, 1,100 videos a month, 120+ brands, 200+ creative minds, 4 divisions | `data/site.js` on diwali.owledmedia.com |
| 100+ branded autos, Bengaluru | Campaign India and MxMIndia on the Wispr Flow launch (search summaries) |
| The Creative Cult, first acquisition | Marketing Mind and BuzzInContent, September 2026 (search summaries) |
| Origin, HOOC, Snoball, OWLED Films | The Diwali site's stalls, and Ayush Wadhwa's LinkedIn (search summary) |

## Check before posting

- [ ] **Music.** The draft uses the reference video's audio as a temp track. Pick the final track inside Instagram, then nudge the cuts to it.
- [ ] **Numbers.** Tracxn lists 140 people (30 Nov 2026) and the site says 200+. The site gives no period for 500M+ views; a job listing says "every month".
- [ ] **People and brands.** The cut shows MS Dhoni, Rashmika Mandanna and her Manyavar co-star, King, Parul Gulati, Wamiqa Gabbi and The Rebel Kid, plus children at the Hero Cycles event. Clear their use in an Owled promo, not only in the original campaign.
- [ ] **Masters.** Shots come from 720p web files. Replace them with the masters, especially the 16:9 films, which are cropped hard.

Left out on purpose: the "Bologe Toh Tum Dikhoge" film (trade press credits it to Move Over), the clips built on politicians, and the F1 broadcast footage.

## Rebuild

`shots.py` is the edit list and `credits.html` is the scroll. Needs ffmpeg, Node with Playwright, and `pip install bpy` for the opening.

```bash
python vhs_scene.py --fonts FONTS --out VHS --frames 0-156 --step 2 --res 540 --samples 7
python build.py --clips CLIPS --vhs VHS --fonts FONTS --work WORK --audio TRACK --out recap.mp4
```

- `CLIPS`: `https://assets.owledmedia.com/diwali-2k26/work/<id>.webm`
- `FONTS`: Google Fonts saved as `Geist.ttf`, `Anton.ttf`, `marker.ttf` (Permanent Marker), `vcr.ttf` (VT323)
- `--cuts DIR` (optional): scene-cut times per clip as `<id>.webm.txt`, so no shot straddles a cut in the source
