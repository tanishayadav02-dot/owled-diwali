"""Edit list. One line per shot: clip id, start second, then crop: centre x, centre y, height (fractions of the source).
Clips: https://assets.owledmedia.com/diwali-2k26/work/<id>.webm. Swap a line to swap a shot."""
SHOTS = [
  ('hc-hero', 1.0), ('fl-pixxel', 3.6), ('or-senco', 14.0, .5), ('sb-rashmika', 3.9), ('sb-wispr-flow', 20.6, .55, .41, .8),
  ('sb-wispr-indians', 5.4, .55, .69, .6), ('hc-district', 23.0, .5, .33, .56), ('fl-airbound', 131.0, .45), ('sb-dhoni', 3.8, .5, .53, .6), ('sb-rashmika', 43.4),
  ('or-hero', 60.7, .62, .5, .8), ('hc-district-fathers', 41.3), ('fl-ringg', 37.9, .38, .44, .58), ('sb-gokwik', 6.9), ('or-senco', 35.8, .47),
  ('sb-kingfisher', 28.4, .5, .33, .64), ('fl-airbound', 60.3, .55), ('sb-boat', 26.2, .45, .32, .6), ('or-zomato', 56.1, .35, .41, .8), ('sb-dhoni', 12.6, .5, .53, .6),
  ('fl-zeebu', 36.9, .6, .44, .58), ('hc-district', 44.2, .6, .32, .6), ('fl-wazirx', 5.9, .45), ('or-hero', 43.3, .5, .5, .8), ('sb-wispr-flow', 86.7, .55),
  ('sb-rvcj', 23.8), ('fl-juspay', 7.1, .5), ('hc-canva', 6.94, .5, .33, .6), ('sb-gokwik', 1.4), ('fl-airbound', 102.8, .7),
  ('sb-king', 1.47, .5, .3, .58), ('hc-zilo', 75.2, .42, .42, .82), ('or-supermoney', 20.4, .5, .56, .84), ('sb-emergent-series-c', 18.5, .5, .42, .8), ('hc-hero', 10.8),
  ('sb-wispr-flow', 127.9, .55), ('hc-district-fathers', 17.7, .5, .36, .66), ('or-senco', 7.8, .5), ('hc-allen', 15.1), ('fl-pixxel', 66.2, .5, .41, .8),
  ('sb-boat', 59.6, .56, .41, .5), ('sb-rashmika', 90.7), ('or-hero', 31.8, .42, .5, .8), ('sb-wamiqa', .46, .5, .33, .64), ('hc-kivi', 2.8, .5, .36, .66),
  ('sb-emergent-100m-arr', 49.4, .5), ('sb-gokwik', 26.1), ('hc-district', 63.5), ('fl-ringg', 68.2, .5, .44, .58), ('hc-hero', 12.5),
  ('sb-rashmika', 82.8, .33), ('or-hero', 54.9, .5, .5, .8), ('sb-wispr-flow', 160.9, .5, .41, .8),
]
# cut points measured from the reference video (seconds). shot n runs CUTS[n] → CUTS[n+1]
CUTS = [5.1667, 5.6333, 6.1, 6.6, 7.1, 7.5667, 7.9667, 8.5, 9, 9.4667, 9.9333, 10.4, 10.9, 11.3333, 11.8333, 12.3, 12.7333, 13.2333, 13.7, 14.1667,
  14.6333, 15.1333, 15.6, 16.0667, 16.5333, 17, 17.4667, 17.9333, 18.4, 18.9, 19.3667, 19.8, 20.2667, 20.7667, 21.2667, 21.7333, 22.2, 22.7, 23.1667, 23.6333,
  24.1, 24.5667, 25.0333, 25.5333, 26, 26.4667, 26.9333, 27.4, 27.8667, 28.3333, 28.8333, 29.3, 29.7667, 30.2333]
END = 32.0
