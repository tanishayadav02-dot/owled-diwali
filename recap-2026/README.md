# OWLED · 2026 RECAP (Instagram reel)

32 seconds, 1080×1920. An owl wing loads a VHS tape marked "2026 RECAP" and presses play. The year then runs in date order as 53 half-second moments from the team's own camera rolls, under one film-credits scroll: a bare floor in June, the office opening in July, golgappas, Onam, Halloween, Diwali, the villa shoot, Secret Santa, and the team under the owl.

## What we took from the reference

| Reference | Ours |
|---|---|
| 0–5.2s: a hand loads a "2026 RECAP" tape and presses PLAY | Same beat, but Owled's crimson owl wing does it, on an OWLED-branded deck |
| 5.2–30.2s: a cut about every 0.47s, on the beat (~127 BPM) | Same cut points, 53 team moments, each with a camcorder date stamp taken from the file's own date |
| One continuous credits scroll, small white type | Same, larger for phones, in Owled's cream and marigold |
| Generic life credits ("Hope on hard days") | Agency credits: real 2026 numbers plus jokes every client and creative will recognise |
| Ends on a sunset | The team laughing under the owl, then an OWLED end card |

## The credits

**2026 RECAP** A year we stayed up for · **STARRING** 200+ creative minds / One very busy owl / and a guest cat · **PRODUCED BY** Origin / OWLED Films / HOOC / Snoball · **WRITTEN BY** Briefs that said "make it viral" · **DIRECTED BY** "Just one small change" · **EDITED BY** 1,100 videos a month and final_final_v9.mp4 · **SHOT ON LOCATION** One bare floor in June / One very full office by July · **CATERING** Golgappas, birthday cake and one new coffee machine · **INTRODUCING** The Creative Cult as our first acquisition · **BOX OFFICE** 500M+ VIEWS · **SPECIAL THANKS** To 120+ brands who said yes to the weird one / To the creators who said "one more take" / To the team who never said good night · **NOTE** No owls slept during the making of this year · **NEXT CHAPTER** See you in 2027

## Caption

> Roll credits on 2026. 🦉📼
>
> June: a bare floor. July: a full house. Then golgappas, a flower carpet, one guest cat and 1,100 videos a month.
>
> To everyone who trusted us with a brief, a camera or a 2 am "quick call?": these credits are yours.
>
> Tag who you'd put under "Directed by". See you in 2027.

Shorter option: *Be kind, rewind. 2026, produced by all of you.*

## Where each fact comes from

| Line | Source |
|---|---|
| 500M+ views, 1,100 videos a month, 120+ brands, 200+ creative minds, 4 divisions | `data/site.js` on diwali.owledmedia.com |
| Bare floor in June, office open in July, golgappas, cake, coffee machine, cat | The Drive folder "Website Content": clips dated 18 June, 17 July, 14 and 20 August, 14 October, 7 August |
| The Creative Cult, first acquisition | Marketing Mind and BuzzInContent, September 2026 (search summaries) |
| Origin, HOOC, Snoball, OWLED Films | The Diwali site's stalls, and Ayush Wadhwa's LinkedIn (search summary) |

## Check before posting

- [ ] **Music.** The draft uses the reference video's audio as a temp track. Pick the final track inside Instagram, then nudge the cuts to it.
- [ ] **Numbers.** Tracxn lists 140 people (30 Nov 2026) and the site says 200+. The site gives no period for 500M+ views; a job listing says "every month".
- [ ] **The team.** These are colleagues, the site crew and the golgappa vendor, not paid faces. Ask before posting, above all the close-ups. The ribbon-cutting shot is cropped to leave out the child in it.
- [ ] **The 30 November shoot.** The crew, a monitor and the set are visible. Check that the campaign is out or that the client is fine with it.
- [ ] **Small things on screen.** A whiteboard behind the laughing shot (19 October), a phone screen (21 September) and a brand mascot (5 September).

Not reviewed: 68 larger clips (about 12 GB) and 33 camera originals (58 GB). Google's download quota on the shared folder stopped them. They include the 2 December event and all the CAM.A and C20xx footage.

Left out on purpose: the rangoli with a swastika (easily misread outside India), beer and pizza boxes, a private handwritten card, and close-ups of the shoot's talent.

## Rebuild

`shots.py` is the edit list and `credits.html` is the scroll. Needs ffmpeg, Node with Playwright, and `pip install bpy` for the opening.

```bash
python vhs_scene.py --fonts FONTS --out VHS --frames 0-156 --step 2 --res 540 --samples 7
python build.py --clips CLIPS --vhs VHS --fonts FONTS --work WORK --audio TRACK --out recap.mp4
```

- `CLIPS`: the Drive folder's files in one directory (mp4, mov, jpg). Convert the two `.heic` stills to `<name>.conv.png`
- `FONTS`: Google Fonts saved as `Geist.ttf`, `Anton.ttf`, `marker.ttf` (Permanent Marker), `vcr.ttf` (VT323)

The first draft, cut from client work instead, is `shots.py` in commit 63aa3f2.
