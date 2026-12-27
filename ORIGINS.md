# Where everything comes from

There are no downloaded pictures, models or sounds in this pack. Everything is made by the scripts in `scripts`, which were written with a lot of help from AI.

| What | Made by | From |
|---|---|---|
| Models and textures of the train, tracks, stations and building machines | `train/arrow_car.py`, `make_train_pack.py`, `build_items.py`, `build_bridger.py`, `build_tools.py` | drawn with code |
| Power stations, poles, towers, lamps, cables, train depot | `train/build_power.py` and everything in `power` | drawn with code |
| Lift | `lift/make_lift.py` | drawn with code |
| Dogs, their fur, beds, bowls, house and toys | `pets/make_pets.py`, `pets/make_dogs.py` | drawn with code. The fur fits on the wolf of the game, but no picture of the game is in here |
| Radio, boombox, music player, headphones, printer, safe, drill | `radio.py`, `music.py`, `printer.py`, `safe.py` | drawn with code |
| Pictures of the items | `render_model.py`, `render_scene.py` | drawn from our own models |
| The screens and buttons | `radio_screen.py`, `music.py`, `printer.py`, `safe.py`, `train/build_power.py` | drawn with code |
| Small text on the buttons | `pixelfont.py` | our own pixel font |
| Text that changes in the game | `assets/stalin/font/*.json` | they point to the font that is in the player's own game. The font is not in this pack |
| Big text on the radio's screen, "BULLET TRAIN" on the train and the text in it, numbers on the buttons of the lift | `radio.py`, `train/arrow_car.py`, `lift/make_lift.py` | pictures of text in Arial Black and Arial Bold. The fonts are not in here |
| Sounds of the radio | `radio.py` | made with maths, no recordings |
| Sounds of the train and the power station | `train/make_train_sounds.py`, `train/make_whoosh.py` | made with maths, no recordings |
| The voice in the train | `train/make_announcements.py` | the computer voice "slt" of Flite, by Carnegie Mellon University |

Flite is free software: Copyright (c) 1999-2017 Language Technologies Institute, Carnegie Mellon University. Its [licence](https://github.com/festvox/flite/blob/master/COPYING) lets everybody use it without a fee. Only the finished sound is in here, no part of Flite.
