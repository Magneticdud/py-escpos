# ESC/POS Code Pages (ESC t n) Reference

This document lists the standard code page mappings for ESC/POS thermal printers. These IDs are used with the command `ESC t n` (or `p._raw(b'\x1b\x74' + bytes([n]))`).

> [!IMPORTANT]
> Mappings can vary between manufacturers (Epson, Star, Citizen, Xprinter, etc.). You can "brute force" the correct code page by running `debug_encoding.py` and checking the output. Always use a debug script like `debug_encoding.py` to verify your specific printer's hardware.

## Common Page IDs

| ID (n) | Name / Encoding | Description |
| :--- | :--- | :--- |
| **0** | **PC437** | USA / Standard Europe (Original IBM PC) |
| 1 | Katakana | Japanese characters |
| **2** | **PC850** | Multilingual (Latin-1) - Standard for Western Europe |
| 3 | PC860 | Portuguese |
| 4 | PC863 | Canadian-French |
| 5 | PC865 | Nordic |
| **16** | **WPC1252** | **Windows Latin-1** (Common for Euro support) |
| 17 | PC866 | Cyrillic #2 |
| 18 | PC852 | Latin-2 |
| **19** | **PC858** | **Multilingual + Euro** (Identical to 850 but with €) |
| 21 | PC857 | Turkish |
| 22 | PC864 | Arabic |
| 23 | ISO8859-7 | Greek |
| 24 | WPC1251 | Cyrillic Windows |
| 25 | PC851 | Greek |
| 26 | PC869 | Greek |
| 27 | PC928 | Greek |
| 28 | PC833 | Khmer |
| 29 | PC874 | Thai |
| 30 | TCVN3 | Vietnamese |
| 31 | TCVN3 | Vietnamese (Docs says it's vietnamese but i'm seeing arabic language) |
| 254 | ??? | Docs says it's often a repeat of Page 0, but for me it's a repeat of page 31 |
| 255 | User-defined | Docs says it varies by printer, but for me it's symbols + euro and hebrew language |

## Deep Dive: Your Printer (Xprinter XP-80T)

Based on my tests, my printer follows these specific rules for Italian/Western European characters:

- **ID 0 (PC437)**: Correct for accents (`àèéìòù`), but usually **NO Euro support**.
- **ID 2 (PC850)**: Standard multilingual, there's no Euro symbol, at least on my printer.
- **ID 16 (WPC1252)**: Often used for Windows compatibility, my printer has support for that, € at byte `0x80`, and accented at the second row.
- **ID 19 (PC858)**: It has both correct accents and the Euro symbol (`€` at byte `0xD5`). I implemented this but I could have used the other one

### Critical Command for International Use
Many Chinese printers (Xprinter, Goin, etc.) have Chinese mode enabled by default, which can block or garble extended ASCII characters. Always use:
`FS .` (`\x1c\x2e`) to exit Chinese mode before printing Western text.
