# DefenderPack 🎨

**The texture pack for all Defender plugins: the train, the power stations, the dogs, the lift, the radio, the music, the printer and the safe.**

![Some of the things in the pack](docs/pack.png)

<sub>Drawn from the models in this pack, not taken in the game.</sub>

## How to install it

Do this once. It works for all Defender plugins.

1. Open the [Releases](https://github.com/DefenderMC/DefenderPack/releases) page of this project. The newest version has the file `DefenderPack.zip` and a line with its **SHA-1**, which is a long row of letters and numbers.
2. Right-click `DefenderPack.zip` there and copy its link.
3. Stop your server and open the file `server.properties`. Fill in these three lines:

   ```
   resource-pack=the link you copied
   resource-pack-sha1=the SHA-1
   require-resource-pack=true
   ```

4. Start the server and join. Minecraft asks whether you want the pack. Press **Yes**.
5. Check it: type `/train kit`, or the command of another plugin that you use. The items should look like the pictures here.

You already have a resource pack? `server.properties` only takes one, so put both together: copy the folder `assets` of this pack into yours.

### It does not work?

| Problem | Answer |
|---|---|
| The items look like normal Minecraft items, or purple and black | Your game did not load the pack. In the server list, edit the server and set **Server Resource Packs** to **Enabled** |
| The old pack is still there after an update | Put in the new link **and** the new SHA-1 |
| The screens are broken | Use the newest plugin and the newest pack |

## Which version of Minecraft

It is made for Minecraft 26.3 (resource pack formats 97 to 120). Some models of the train do not work in older versions.

The pack hides the white square under the mouse in all inventories, because it would cut the big buttons on our screens into pieces.

## What is in here

| Folder | What it is |
|---|---|
| `pack` | The finished pack |
| `scripts` | The Python scripts that make it |
| `tables` | Where each picture is in the fonts of the screens. The plugins have the same files in `src/main/resources` |

## Change it

For a small change, edit the files in `pack` and run this. It checks the pack and writes `DefenderPack.zip`. It only needs Python 3.

```
python scripts/make_zip.py
```

To make everything again from the scripts, install `scripts/requirements.txt` first. **This overwrites the folder `pack`.**

```
python scripts/make_all.py
```

- It takes about a quarter of an hour and keeps the finished sounds. With `--sounds` it makes them again too. That needs `ffmpeg` with libvorbis and flite.
- The big text on the radio and the train is drawn with Arial, which comes with Windows. Without it the text looks different, see `scripts/fonts.py`.
- The dogs are not made again, only copied. `scripts/pets` needs the shape of the wolf out of the game for that, and that is not in here.
- At the end `scripts/light` makes everything smaller: it packs the pictures better and leaves out sides that nobody can see.
- If a file in `tables` changes, copy it into the plugin too, or the buttons are in the wrong places.
- To show names on the radio, put them into `NAMES` in `scripts/radio.py`.

## Good to know

- The inner name `stalin:` is from the first version. Items that players already own depend on it, so it stays.
- Where every picture and sound comes from is in [ORIGINS.md](ORIGINS.md).

## About

Made by Defender_XD1 for our own SMP, with a lot of help from AI. Tested on Minecraft 26.3.

## Licence

[GPL-3.0](LICENSE)
