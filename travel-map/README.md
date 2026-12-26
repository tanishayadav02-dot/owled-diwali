# Travel map animation

A 9:16 globe flyover of a trip list: planes fly arcs, cars follow roads, countries light up, and it ends on a stats card. Separate from the Diwali page; nothing there links here.

## Change the trips

1. Edit `trips.json`: places (name, country, lat, lon), then the legs in order as `[place, "plane" | "car" | "bus"]`. A car or bus leg can take extra `[lon, lat]` points to steer its road.
2. Rebuild the data: `python3 src/build_routes.py NE_DIR trips.json data.js`
3. Watch it: `python3 -m http.server`, then open `/travel-map/`
4. Export: `node src/render.js out.mp4 60` (needs Playwright and ffmpeg)

Several versions can live side by side: build `trips-NAME.json` into `data-NAME.js`, watch it with `?v=NAME`, export it with `V=NAME node src/render.js …`. `bhopal` is one such version.

`NE_DIR` holds these zips from naturalearth.s3.amazonaws.com: `10m_cultural/ne_10m_roads.zip`, `10m_cultural/ne_10m_admin_0_countries_ind.zip` (borders as India draws them), and for the texture `10m_physical/ne_10m_land.zip` and `ne_10m_minor_islands.zip`. Python needs `pyshp shapely networkx numpy scipy pillow rasterio`.

The sharp imagery and the roads cover 66-110°E, 5-36°N. For trips elsewhere, change the bounds in `src/build_texture.py`, `src/build_routes.py` and `REGION` in `map.js`, then rebuild the texture. A new country also needs a flag in `flag()` in `map.js`; the highlight supports two countries.

## Credits

NASA Blue Marble (public domain). © ESA WorldCover project 2021, contains modified Copernicus Sentinel data, CC BY 4.0: keep the credit line on the end card. Natural Earth (public domain). Inter font (OFL).
