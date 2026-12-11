# Changelog

## 0.1.1-alpha (2026-12-11)

- Fix: the Steam edition of *Worms* was not found – its files sit one level deeper (`WormsCD\`,
  `DriveC\WORMS\`). Both are now tried, also below `Worms1Dir=`.
- Steam libraries are read from the registry and `libraryfolders.vdf` (other drives included).
- If nothing is found, the log names where to get Worms 1 legally.

## 0.1.0-alpha (2026-12-11)

First public alpha – a just-for-fun learning module.

- Worms, weapons, objects and graves as Worms 1 sprites from your own Worms 1 / Worms United copy,
  integer-scaled (`Scale=3`); red stand-ins for W:A-only weapons.
- Worms 1 ninja rope / bungee line, labels and world texts in the Worms 1 font, shot power bar.
- Land block filter (colours only, collision outline unchanged).
- Worms 1 water (glitchy, see README).
- Announces itself in online lobbies and in the game chat (inherited from wkMinimal).
