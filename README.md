# Voyager Silver cardskin

A [Card Magician](https://codeberg.org/mator/card-magician) cardskin with the
silver frames from the Voyager MSE pack
([Voyager-MTG/Full-Silver-Pack](https://github.com/Voyager-MTG/Full-Silver-Pack)).

The cardskin's color key is `i`, matching the MSE pack's file names. A project
uses it by binding one of its custom colors to it:

```yaml
symbol: V
name: Silver
kind: color
color: "#6f65a3"
cardskin:
  id: magic/voyager-silver
  color: i
```

Assets the cardskin doesn't provide are recolored from the custom color.

## Layout

`cardskin/` is the extension. Its files mirror the `assets` folders of the
cardparts they restyle: `cardskin/magic/M15/Frame/frame/standard/i.jpg` replaces
`cardparts/magic/M15/Frame/assets/frame/standard/w.jpg` for this color.

## Importing from MSE

`tools/import_mse_assets.py` rebuilds `cardskin/` from an extracted MSE pack.
It matches each white Card Magician asset to the MSE file it came from (by
content, then by appearance) and copies that file's `i` sibling.

```sh
python3 tools/import_mse_assets.py ../card-magician/extensions/cardparts \
    ~/mse-silver/data cardskin i --skip magic/M15/Frame/frame/fnm/il.png
```

`fnm/ilcard.png` in the pack is red, so it is skipped.

## Installing

Package with `cmpack` and install the `.cmpkg` in Card Magician, or copy it into
a local checkout while developing (symlinks are not served):

```sh
cmpack cardskin
tools/deploy.sh ../card-magician
```
