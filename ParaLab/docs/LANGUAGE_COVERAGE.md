# Language coverage notes

The stock Paradise/My Lab language resources are stored in a fixed archive with nine entries. ParaLab's ROM converter adds supported Traditional Chinese variants by transforming the existing Chinese text/font data; it does not create a new language slot.

Changing every in-game label to 80 languages requires, per language:

- translated strings for every supported text table and archive entry;
- glyph bitmaps and mappings for all required characters, plus layout/line-wrap handling;
- ROM archive and checksum updates;
- game/runtime and, where applicable, menu firmware changes to select and render each new language.

A UI dropdown or a byte-range write alone cannot safely do this. The browser site therefore preserves the original supported ROM language choices and explains the limitation. The range editor is a generic low-level tool; edits are the user's responsibility and are exported as a separate ROM copy.
