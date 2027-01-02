# Asset list
Check this list first. Use what is here and change it for the new video (clothes and colours in cast.json, light, things, layout). Make new only what is missing, check it, save it here and add a line.
Start of every video: make/kit (README.md there), all ready places, people, animals and things in one work folder. Part names for clothes: `python3 parts.py ppl/FILE.glb`.
.xz files must be opened first (xz -d). Models are glb with meshopt compression.

## people (bones + actions). Body, skin and hair: MakeHuman, CC0. Clothes: our own
| File | Who | Actions |
|---|---|---|
| murugan | worker, blue checked shirt, brown pants, red turban | crank, guide, lower, walk, ease |
| kannan | 1914 worker, cream shirt, tied veshti, white turban | crank, guide, walk, ease |
| mani | village man, yellow checked shirt, grey pants | walk, ease, idle |
| karthik | engineer, blue shirt, jeans, yellow helmet | press, levers, lower, hello, walk, ease, button, touch, wave |
| raja | petrol bunk worker, red shirt, blue pants and cap | show, ease, hello, walk |
| thatha | grandfather, white shirt, tied veshti, orange towel | idle, hello, wave, walk, ease |
| selvi | village woman, red saree | pull, idle, walk, ease |
| meena | young woman, blue-green saree | idle, walk, ease, hello |
| paatti | grandmother, grey hair, cream saree | idle, walk, ease, hello |
| kutty | school boy | lookup, hello, ease, idle, wave |
| selvam, selvam_shirt | farmer, two looks, always the same look | walk, ease, carry, pour, pushp, crank, pedal, tired, shade, hammer |

Pictures: people/preview.jpg. Rules: skin natural brown to medium brown, decent clothes, veshti tied between the legs (never like a skirt), different people and clothes from video to video. Only selvam always stays the same.
Not saved yet: sitting, running, climbing. Make them, or a new person, when a script needs it.
How to make or change a person: make/people (setup.sh once, then NAME.py; ACT=walk,ease NAME.py adds movements). extra.py has shirts, checks, pants, tied veshti and saree colours.
biologist.glb.xz: scientist, brown checked shirt, green pants; actions crawl, ease. MakeHuman CC0
extra actions, beside the normal files (same person; use the file name in cast.json): kutty_pet (pet, hello, ease; kneels and pets a dog), meena_spread (spread, ease; dosa), paatti_lay (lay, ease; lays a blanket), thatha_sit (sit, ease). MakeHuman CC0
paatti_flower.glb.xz: grandmother strings jasmine, sitting (flower, ease). MakeHuman CC0
muthu.glb.xz: Muthu, Selvam's friend, clean-shaven, smiling, orange checked shirt, brown pants (laugh, ease). selvam_drive, selvam_shirt_drive: Selvam sitting on the tractor (drive, drivelev = pulls the lift lever, ease). mani_laugh: Mani laughing and pointing (laugh, ease). MakeHuman CC0
| kutty_hammer, paatti_press | boy Kutty with a hammer stroke; Paatti presses a wall switch (sparrow house) | hammer, press, ease |
| paatti (2026-12-31) | saree now covers the whole chest, long blouse, no bare waist | ease, hello, idle, walk; press |

## nature/nature.glb (one file, parts by name). Own Blender models; tree and bush are scans (Poly Haven, CC0)
palmA, palmB (close), palmF (far), tree, bush, houseA, houseB (tiled houses), houseC (two floors), tower6 (six floors), hut + hutroof

## machines/borewell.glb (one file, parts by name). Own Blender models
drilling lorry (rig, mast, jacks, wheels whS and whD), drill bit, submersible pump and motor whole and cut open, impeller, rotor, ground motor pump (mono), tripod, control panel, two-floor house (homeB, homeF, homeI, homeS), flats, water tank, tap, shower, pot, coconut whole and cut
tr.glb.xz: red farm tractor in parts (body, bonnet, seat, steering wheel, mudguards, rims, lift arms and rods). Weathered Tractor by Dmitriy Korotkov, Sketchfab, CC BY 4.0, changed

## props/props.glb (one file, parts by name). Scans, Poly Haven, CC0
aircon, brasspot, cement, chair, crate, jerry (jerrycan), lifebuoy (has real writing: blur or cover it), peri (flowering plant), pottedB, scgrass, shrub, stoneA, stoneB, tyreold, weed
- doghouse.glb: wooden dog house in parts, small s_ and big b_ (floor, back, left, right, leftV and rightV with air holes, frontM door in the middle, frontS door at the side, sills, roofF, roofB, part = inner wall), brick, steel bowl. Own Blender model, script make/props/doghouse.py
dog_remake_props.glb.xz: lantern, fan, sofa, table, vases, roots, frame, clock, clay pot, diya, bed, boulder (Poly Haven CC0); cow by Josue Boisvert, Sketchfab, CC BY 4.0, changed
w_nest (weaver nest: full, cut, knot, ring, helmet, far), w_palm (palmyra, fan leaves, paddy tuft and ear) .glb.xz: own models. Scripts in make/weaver
w_robin1.glb.xz (sitting small bird: High-Per Realistic Europen Robin by SDPM Esare, Sketchfab, CC BY 4.0, changed), w_flyrest.glb.xz + w_flap.bin.xz + w_fly.webp.xz (flying small bird with 16 wing frames: bird fly by mr.film, Sketchfab, CC BY 4.0, changed). Coloured as male and female baya weaver in src/weaver.js
w_nest v2 and w_bld.bin.xz: nest that is woven strip by strip (knot, ring, helmet, finished), own model

## surfaces. Photo surfaces, Poly Haven, CC0. n_ files are the matching bump and shine maps
concrete, crack, floor, ground, leafy, n_concrete, n_crack, n_ground, n_leafy, n_painted, n_plate, n_rock, n_soil, n_tiles, n_wood, painted, plate, rock, rust, sand, soil, tiles, wood
snow, asphalt, bark, marble with n_ maps; fir0-2: snowy fir trees as see-through pictures. Poly Haven CC0

## sky. Poly Haven, CC0
day, sunset, storm, dawn, dusk (hdr = light, webp = picture), sun.json = sun position in each

## effects. Own simulations
wall_break (wall hit by an iron ball), pour (liquid poured into a jar)

## animals
- mani_dog.glb: Indian country dog Mani, tan, red collar, bones (animals; use with person(), scale .0083, faces +z). Actions: walk (62 cm a cycle), trot (88 cm), standing, sitting, lie, curl (shivering), sleep, pant. Made from "Animated Dog, Shiba Inu" by quander (Sketchfab), CC BY 4.0, changed: credit needed in the description. Script make/animals/mkdog.py
mani_dog.glb.xz: Mani repaired (paws, whiskers, eyelids in standing and sitting). husky also has liepeek. dog: Animated Dog, Shiba Inu by quander (CC BY), changed
husky, wolf, wolfpup .glb.xz: same skeleton and actions (lie, liepeek, sleep, walk ...), fur by beast() in worlds.js. dog: Animated Dog, Shiba Inu by quander (CC BY), changed
d_duck.bin, d_duckling.bin + d_white, d_brown, d_yellow .webp (.xz): white duck, brown duck, yellow duckling with bones, moved by code in kit/src/farm.js (stand, walk, swim, eat, look). Duck: Redhead Duck by Innovation Studio, Sketchfab, CC BY 4.0, changed
d_fox.glb.xz: red fox, walk and dig by code (foxA). Fox-rigged by freddy1231, Sketchfab, CC BY 4.0, changed
d_fish.bin + d_fish.webp (.xz): silver pond fish, swims by code. Scan from ffish.asia / floraZia.com, CC0
| cat, crow | orange cat that walks and reaches with a paw (cat Walk by Erina eka syaharani, CC BY 4.0, changed); standing crow, also used as myna (Crow by zixisun02, CC BY 4.0, changed). Code: make/kit/src/sparrow.js catG, crowG | walk, reach, look |
| termite, mound | termite worker and soldier (Termite by MotionReel, CC BY 4.0, changed); queen, 6 ft mound whole and cut open with nest, broken wall, fungus garden (own work). Code: make/kit/src/termite.js, make/kit/worlds_mound.js | walk, carry a mud ball, crowd, breathe |
| c_hen, c_henL + c_brown, c_dark, c_gold, c_white .webp (.xz) | hen with bones, near and far version, 4 feather colours. Chicken by pooiloui2, Sketchfab, CC BY 4.0, changed: https://sketchfab.com/3d-models/chicken-98830a78e8c54354a7fbe5ca8346fbf9. Code make/kit/src/hen.js, script make/hen/hen.py | stand, walk, sit, sleep, peck, scratch |

## make
kit: starter kit for every new video, see its README.md
dog_remake_worlds.js: snow land, wolf hill, den cut open, igloo, wedding hall, porch, family home, street, banyan, straw; mkdog.py: makes Mani, husky, wolf, pup
acts.py: new actions crawl, pet, lay, spread, sit; biologist.py: the scientist
dog_remake_life.js: life.js with wind in grass and leaves, the second props file (props2) and right part sizes
weaver: scripts for the nest, palm, paddy and birds
kit: worlds_weaver.js (pond, paddy, nests, snake, birds, thinnai), tale_drawn.js (hand-drawn night scene). To use: cp extra_weaver.json extra.json, rename to extra files and add them in mkshots.py after worlds.js
kit engine: weaver.js added (birds, rat snake, nests)
duck: duck3.py, fish.py, foxe.py (make the ducks, fish and fox)
kit: worlds_duck.js + extra_duck.json (backyard pond farm: black liner, coop, bio filter, solar, rain tank, incubator, battery, fence cut open, under water, coop inside, paddy side)
weaver v2: nest script with building order
kit: worlds_weaver.js v2
weaver.js v2: feathers, gripping legs, building nest
shots.js: duck, tractor and weaver links together again
weaver.js: works again with only the palm (duck set)
kit: worlds_chicken.js (wheeled hen coop with lever, nest box, brick house yard, coconut grove, vegetable garden, soil cut open, tractor field), src/pose.js (any saved person moved by code)

- make/stt: speech to text (TinyASR), word times of a voice for all video skills, with README
