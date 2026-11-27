# Fonts

Font files are not shipped because they are commercial or Apple-licensed. Drop your own copies here with these exact file names, and the builder will use them automatically:

| Family | File name | Role |
|---|---|---|
| Europa Grotesk SH Bold | EuropaGrotesk-SHBold.otf | primary (bold-stack) |
| SF Pro Display Bold | SF-Pro-Display-Bold.otf | primary (letterbox) |
| Clausten | Clausten.otf | primary (cine-serif) |
| Poppins SemiBold | Poppins-SemiBold.ttf | primary (big-word) |
| Autography | Autography.otf | cursive word |
| Palisade | Palisade.otf | cursive word |
| Priestacy | Priestacy.otf | cursive word |
| Roundhand | Roundhand-Regular.ttf | cursive word |

If a file is missing, the builder falls back to bundled fonts: Inter for headlines and Playfair Display italic for the cursive word. That means the skill works without adding anything here.

To use other fonts, edit `FONT_FILES` and `FONT_PAIRS` in `scripts/build_reel.py`, or set `"fonts": {"primary": ..., "secondary": ...}` in a plan.
