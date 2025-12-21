import argparse
import sys
from escpos.printer import Network, Dummy
from PIL import Image, ImageDraw

def create_test_image():
    """Creates a simple test image programmatically."""
    img = Image.new('RGB', (200, 100), color = (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((10,10), "Hello World", fill=(0,0,0))
    d.rectangle([50, 50, 150, 90], outline="black", width=3)
    return img

def run_test(ip_address, is_dummy=False):
    print(f"Starting printer test. Target: {ip_address} (Dummy: {is_dummy})")
    
    try:
        if is_dummy:
            p = Dummy()
        else:
            # Standard port for raw printing is 9100
            p = Network(ip_address, port=9100)

        # 1. Disable Chinese mode to unlock extended characters (FS .)
        p._raw(b'\x1c\x2e')

        # 2. Set code page to CP858 (Page 19 on this printer)
        # This page supports both Italian accents and the Euro symbol (0xD5)
        p.charcode('CP858')

        # Configure Profile based on user specs
        # 80mm paper, 72mm printable, 203 DPI
        # 72mm / 25.4 inch * 203 dpi = ~576 dots
        # p.profile.media is a dictionary
        p.profile.media['width']['pixels'] = 576
        p.profile.media['width']['mm'] = 80
        # p.profile.media.fmt_width = '80mm' # Some versions might use this

        # 1. Text Tests
        print("Testing Text...")
        p.text("--- Text Test ---\n")
        p.text("Hello World\n")
        
        p.set(align='left')
        p.text("Left Align\n")
        
        p.set(align='center')
        p.text("Center Align\n")
        
        p.set(align='right')
        p.text("Right Align\n")
        p.set(align='left') # Reset

        p.text("\n--- Text Size & Style ---\n")
        p.set(bold=True) # Bold
        p.text("Bold Text\n")
        p.set(bold=False)
        
        p.set(underline=1) # Underline
        p.text("Underlined Text\n")
        p.set(underline=0)
        
        p.set(width=2, height=2)
        p.text("Double Size (Library)\n")
        p.set(width=1, height=1) # Reset

        # Debug Text Size
        p.text("\n--- Debug Text Size ---\n")
        
        # Method 2: Raw GS ! (Select character size)
        # 0x11 = Double Width (1) and Double Height (1)
        p._raw(b'\x1d\x21\x11') 
        p.text("Raw GS ! Double Size\n")
        p._raw(b'\x1d\x21\x00') # Reset

        # Method 3: Raw ESC ! (Select print mode)
        # 0x30 = Double Width (Bit 5) and Double Height (Bit 4)
        p._raw(b'\x1b\x21\x30')
        p.text("Raw ESC ! Double Size\n")
        p._raw(b'\x1b\x21\x00') # Reset

        p.set(invert=True)
        p.text("Inverted Text\n")
        p.set(invert=False)

        # 2. Barcode Tests
        print("Testing Barcodes...")
        p.text("\n--- Barcode Test ---\n")
        # EAN13
        p.text("EAN13:\n")
        p.barcode('123456789012', 'EAN13', 64, 2, '', '')
        
        # CODE39
        p.text("CODE39:\n")
        p.barcode('TEST1234', 'CODE39', 64, 2, '', '')

        # 3. QR Code Test
        print("Testing QR Code...")
        p.text("\n--- QR Code Test ---\n")
        p.qr("https://www.google.com")

        # PDF417 via Raw Commands (Re-implemented with long string)
        # Standard ESC/POS PDF417 sequence
        try:
            p.text("\nPDF417 (Raw - Long String):\n")
            # 1. Set columns (0 = auto)
            # GS ( k pL pH cn fn n
            # pL=3, pH=0, cn=48, fn=65, n=0
            p._raw(b'\x1d\x28\x6b\x03\x00\x30\x41\x00')
            
            # 2. Set number of rows (0 = auto)
            # cn=48, fn=66, n=0
            p._raw(b'\x1d\x28\x6b\x03\x00\x30\x42\x00')
            
            # 3. Set module width (2-8)
            # cn=48, fn=67, n=3
            p._raw(b'\x1d\x28\x6b\x03\x00\x30\x43\x03')
            
            # 4. Set error correction level (ratio)
            # cn=48, fn=69, n=48 (Level 0) to 56 (Level 8). Let's use Level 1 (49)
            p._raw(b'\x1d\x28\x6b\x04\x00\x30\x45\x31\x00') # Error correction
            
            # 5. Store data
            # cn=48, fn=80, m=48, d1...dk
            # Using a longer string as requested
            data = b"PDF417 TEST DATA - This is a longer string to ensure the barcode is generated with sufficient size and complexity for testing purposes."
            length = len(data) + 3 # m + data
            pL = length % 256
            pH = length // 256
            p._raw(b'\x1d\x28\x6b' + bytes([pL, pH]) + b'\x30\x50\x30' + data)
            
            # 6. Print
            # cn=48, fn=81, m=48
            p._raw(b'\x1d\x28\x6b\x03\x00\x30\x51\x30')
            p.text("\n")
            
        except Exception as e:
            print(f"PDF417 Raw Error: {e}")

        # 4. Image Test (Comparison)
        print("Testing Image Comparison...")
        p.text("\n--- Image Comparison ---\n")
        
        images = ['bonk-bw.png', 'bonk-dither.png', 'bonk-rgb.png']
        
        for img_name in images:
            try:
                print(f"Printing {img_name}...")
                p.text(f"Image: {img_name}\n")
                # Load image
                # impl='bitImageRaster' is often standard, but default should work.
                # We rely on library to handle conversion.
                p.image(img_name) 
                p.text("\n")
            except Exception as e:
                print(f"Failed to print {img_name}: {e}")

        # 5. Cut
        print("Testing Cut...")
        p.text("\nEnd of Test\n")
        p.cut()

        if is_dummy:
            print("\n--- Dummy Output ---")
            # Dummy driver stores output in _output list (bytes)
            # We can print hex or try to decode what's printable
            output_bytes = p.output
            print(f"Generated {len(output_bytes)} bytes of commands.")
            # print(output_bytes) # Uncomment to see raw bytes

        print("Test completed successfully.")

    except Exception as e:
        print(f"Error during test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Test ESC/POS Printer')
    parser.add_argument('--ip', type=str, default='192.168.10.9', help='Printer IP address')
    parser.add_argument('--dummy', action='store_true', help='Run in dummy mode (no physical printer)')
    
    args = parser.parse_args()
    
    run_test(args.ip, args.dummy)
