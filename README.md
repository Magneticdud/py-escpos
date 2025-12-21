# ESC/POS Printer Test POC

This is a Proof of Concept (POC) Python script to test a Chinese ESC/POS receipt printer (specifically the Xprinter XP-80T, which is supposedly compatible with the Epson ESC/POS protocol).

## Features

The script `printer_test.py` performs the following tests:
- **Text Printing:** Tests various alignments (left, center, right), text sizes (normal, double width/height), and styles (bold, underline, inverted).
- **Barcodes:** Prints EAN13 and CODE39 barcodes.
- **QR Codes:** Prints a standard QR code.
- **Images:** Generates and prints a simple test image using Pillow.
- **Image Printing Tool:** The script `print_image.py` allows printing any image file, automatically scaling it to the paper width.
- **Hardware:** Tests the paper cut function.
- **Graphical Tool:** The script `printer_gui.py` provides a desktop interface to print multiline text with custom sizing.


## Requirements

- Python 3.x
- Networked ESC/POS printer (default IP: `192.168.10.9`, Port: `9100`)

## Installation

1.  Clone the repository or download the files.
2.  Install the required Python dependencies:

    ```bash
    pip install -r requirements.txt
    ```

## Usage

### Run the Test

To run the test with the default printer IP (`192.168.10.9`):

```bash
python printer_test.py
```

To find the IP address of your printer, you can quickly tap three times on the "FEED" button on the printer, and it will print a receipt with the IP address and other information. If you have WeChat installed on your phone, you can also use it to scan the tencent-proprietary QR code variant on the receipt to set the IP address using that. Luckily my printer came with DHCP enabled, even though the Chinese user manual states otherwise.

### Options

-   **Specify IP Address:**
    ```bash
    python printer_test.py --ip 192.168.1.200
    ```

-   **Dummy Mode (No Printer Required):**
    This mode is useful for verifying the script logic without a physical printer. It generates the commands but does not send them to a device.
    ```bash
    python printer_test.py --dummy
    ```

### Image Printing Tool

Use `print_image.py` to print a specific image file adapted to the printer's width.

```bash
python print_image.py path/to/your/image.jpg
```

#### Options

- **Specify IP Address:**
  ```bash
  python print_image.py path/to/image.jpg --ip 192.168.1.200
  ```

- **Adjust Target Width (dots):**
  Default is 576 dots (for 80mm paper).
  ```bash
  python print_image.py path/to/image.jpg --width 384
  ```

- **Disable Paper Cut:**
  ```bash
  python print_image.py path/to/image.jpg --no-cut
  ```

- **Dummy Mode:**
  ```bash
  python print_image.py path/to/image.jpg --dummy
  ```

### Graphical Printing Tool

Use `printer_gui.py` for a user-friendly interface to print custom text.

```bash
python printer_gui.py
```

#### Features:
- **Multililne Text Input:** Type or paste your text directly.
- **Double Size Line:** Specify which line should be printed larger (width and height).
- **Interactive Configuration:** Set IP address and toggle Dummy Mode directly from the window.

## Configuration

The script is currently configured for a printer with the following specifications:
-   **Paper Width:** 80mm
-   **Printable Width:** 72mm (576 dots)
-   **Resolution:** 203 DPI

You can modify these settings in `printer_test.py` if your printer differs.

## Character Encoding & Accents

If the printer does not correctly print accented characters (e.g., `àèéìòù`) or the Euro symbol (`€`), ensure you are using the correct code page.

For the **Xprinter XP-80T**, tests show that:
- **CP858 (Multilingual + Euro)** is the correct code page for both Italian accented characters and the Euro symbol.
- It corresponds to **Page ID 19** on the physical printer.
- To set this in your code (and ensuring Chinese mode is disabled):
  ```python
  p._raw(b'\x1c\x2e') # Disable Chinese mode
  p.charcode('CP858')
  ```

You can use `debug_encoding.py` to verify other code pages if needed (the output will be long around one meter). For a complete list of standard Page IDs, see [pages.md](pages.md).

## Credits

-   Test images (`bonk-bw.png`, `bonk-dither.png`, `bonk-rgb.png`) courtesy of [Spriters Resource](https://www.spriters-resource.com/custom_edited/bonkgenjincustoms/asset/488968/).

## License

This project is licensed under the GNU General Public License v3.0 (GPLv3). See the `LICENSE` file for details.

## Sample Receipt

![Sample receipt](scan.jpg)
