# Starter kit: the engine with all ready places, people, animals and things
Start a new video from here, never from an empty folder: `bash scripts/start_video.sh WORK CHANNEL` (in the skill) puts this kit, all models and the channel logo in WORK and installs what is needed.

| File | What to do with it |
|---|---|
| cast.json | who is in the video and their clothes: `"kutty_pet": {"file": "kutty_pet", "dress": {"veshti": "#d9762b"}}`. Left = part of a material name (listed in LIST.md or by `python3 parts.py ppl/FILE.glb`), right = new colour ("#hex" keeps folds, checks and borders, "=#hex" is one plain colour). The same file can stand twice under two names with other clothes. "colors": {"old hex": "new hex"} changes walls, roofs, floors and wood everywhere |
| worlds.js | the ready places. Change light, things and layout here for the new story; add new places here |
| head.js | text boards (tx), camera moves, blanket, straw, puddle, damp, wind |
| s1.js | the shots. The ones in it are only a demo of every place: delete them and write the shots of the new script |
| camfix.js | cameras changed after check_camera.js |
| meta.json, cues.json, words.json, script.txt, events.py | name and length, time map, word times, script, sounds of the new video |

Build: `python3 mkshots.py && python3 sync.py && python3 build.py`, look: `bash r.sh out .4 6 "1 4 7" 300`.
Places: snowS (snowH, nestH), wolfHill, tunnel, denCut + denSky, iglooS, hallS (wedding hall) + candle, porchS + porchHut, homeS + dogBed, kitchenS (dosa), hayG + cow, streetS, banyanS, yard2, macro (giant straw), dayS, hot, stormS, nightSky, sky(day sunset storm dawn dusk).
Living: mani, husky, beast (wolf, wolfpup, fur), bio, person(FX, place, name, action, x, y, z, turn, {options}).
Trees, grass and reeds stand still. Only a shot that needs it (wind, storm, something that passes or touches them) returns `sway`: `sway:.5` whole shot, `sway:[1.2,3,.5]` only from 1.2 s to 3 s of the shot, soft start and stop. About .25 light breeze, .5 wind, 1 or more storm. sync.py lists these shots.
Channel name on objects: `tag(parent,x,y,z,turn,width,colour)` on a wall, pot, box, vehicle or machine, `nameBoard(sc,x,y,z,turn,width)` = small wooden board. Then `node check_tags.js` must say PASS (mandatory, M43).
A ready place must not look the same as in the last video: other colours, time of day, things, camera.

Weaver bird set (2026-12-26): worlds_weaver.js = pond, paddySide, field, cutS, evening, nest(knot ring helmet nest cut), colony, thinnai, snake, bird (sit, fly), flyer, rib, carry, eggs, clayL. Use: `cp worlds_weaver.js extra_worlds.js; cp extra_weaver.json extra.json` (scale 4: 1 unit = 25 cm). tale_drawn.js = hand-drawn night tale (canvas): `cp tale_drawn.js tale.js`.

Duck farm set (2026-12-26): worlds_duck.js = land, liner, rim, pondW (water with mirror), ramp, coop, gutter, tank, filt (bio filter), solar, pumpS, meterB, farmHouse, farm(sc, parts), UW (under water), incRoom, incub, batt, hatchE, swarm, larva, tub (duckweed), pan, fenceCut, cutNight, cutDay, coopIn, vayal, curryT, duck / fish / foxA from src/farm.js. Use: `cp worlds_duck.js extra_worlds.js; cp extra_duck.json extra.json`. Units: metres.

Tractor set (2026-12-27): worlds_tractor.js = farm (field: raw, worked, cut open, mud), fieldSky, shedS, gearS (13:52 teeth), diffS (lock), hydS (hydraulic lift), roadS, mudS + pool, kick / splat / PLS (thrown soil), T2 badges, crops, mist; src/tractor.js = tractor (plain cart or full), plough, seedDrill, sprayer, trolley, liftLever, bigTyre, gears. go(tr, z(t), {slip, lift, st}) drives it, selv(tr) puts Selvam on the seat. Use: `cp worlds_tractor.js extra_worlds.js; cp extra_tractor.json extra.json` and machines/tr.glb.xz opened beside it. Units: metres, faces +z.

Pongal pot set (2026-12-28): worlds_pongal.js = potG (clay | steel, any size), cutPot (cut open, food face with heat and burnt layer), foamG (rises and runs over), flames, stove, folk (small far people, stand | run), rowMany (street of tiled houses with thinnai), lorries (rice lorries), flats12, land (paddy from above), bigS (village with the 36 m pot), deepS + bubble (inside the pot), jet, homeC (courtyard, kolam, sugarcane, banana leaf), steamPipes, burstS, erupt, brokenPot, streets, homeCut; text: tile, tick, PT, thermo, dayDial. Use: `cp worlds_pongal.js extra_worlds.js`. Units: metres. cast.json can stay empty.

Weaver additions (2026-12-29): hangSign, twig, flyLeaves, stormP, nestW(p,h(t)), eggsR, thumb, rays, dash, hammer, villageP in worlds_weaver.js. The snake on a palm trunk: helix points round the trunk, up:[0,.15,1].
Cake set (2026-12-30): worlds_cake.js (needs worlds_pongal.js in front: `cat worlds_pongal.js worlds_cake.js > extra_worlds.js`) = cakeG (tier cake of any size: squash per floor, floors drop or fly, cut open, pillars, bulbs), topper, fworks/fwL (fireworks with light), beams, townS (town square: night | dusk | dawn | sunset, lit windows, bulb strings), clockT, knifeG, flats7, ovenH, rawCake (heat view), spongeS, bakeS, wedS/wedC, houseCut, longC (long cake on tables, can be eaten), kitch, sliceG, bann (name banner), plate/flagP/PC (icing text), TNP (Tamil Nadu outline), thinG (lighter mesh). music.py = original New Year tune under the voice: python3 music.py voice.wav out.wav mixed.wav, then mp3 at 320k (192k lowers the voice 0.26 dB).
