# Workspace

Drag the edge of Wonderdraft's side panel to make it wider, and see more symbols at once. A mod for Wonderdraft, run by
[Cartouche](https://github.com/thekannen/cartouche), a free mod manager.

This mod is free and unofficial. It is not made, sponsored or endorsed by the
makers of Wonderdraft.

## Install

1. Install [Cartouche](https://knownframe.com/cartouche/docs/getting-started/).
2. In Cartouche, choose **Install Mod…** and paste this address:
   `https://github.com/thekannen/workspace/releases/latest/download/mod.json`
3. Turn the mod on, then start Wonderdraft.

## Use

Open a map. There is a thin strip along the left edge of the side panel. Drag
it left to make the panel wider, or right to make it narrower. The symbol and
tree lists show more columns as they get more room, and never fewer than three.

The mod remembers the width for next time.

More help is in the [Workspace docs](https://knownframe.com/workspace/docs/).

## What it touches

- **Network:** nothing. It uses no online services.
- **Accounts:** none needed.
- **Files:** one small file with the panel's width, in the mod's own data
  folder. Nothing else.
- **Your map:** it doesn't change your map.

## Supported versions

Wonderdraft 1.1.8.2. Tested on Windows. Not tested on macOS or Linux, or with
other skins or interface scales.

## Making your own mod

Workspace is one short file, [mod/main.gd](mod/main.gd). [examples/undo-demo](examples/undo-demo/main.gd) is a second small
mod that does what this one doesn't: a panel with a slider and a button, and a symbol placed as one undo step. It isn't part
of the release. To try it, use the Developer page in Cartouche.

The [guide to writing mods](https://knownframe.com/cartouche/docs/writing-mods/) covers the rest.

## Licence

MIT: free to use, change and share. See [LICENSE](LICENSE).
