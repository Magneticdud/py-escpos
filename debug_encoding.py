import argparse
import sys
from escpos.printer import Network, Dummy

def print_char_map_numeric(p, page_id):
    """Prints a character map using a raw numeric ID for ESC t."""
    try:
        p.text(f"\n--- Raw Page ID: {page_id} ---\n")
        # ESC t n
        p._raw(b'\x1b\x74' + bytes([page_id]))
        
        # Test string with common Italian chars as raw bytes
        # In many tables: à=85, è=8A, é=82, ì=8D, ò=95, ù=97 (PC850/858)
        # In CP1252: à=E0, è=E8, é=E9, ì=EC, ò=F2, ù=F9, €=80
        p.text("Raw Bytes Test (85 8A 82 8D 95 97): ")
        p._raw(b'\x85 \x8a \x82 \x8d \x95 \x97\n')
        p.text("Raw Bytes Test (E0 E8 E9 EC F2 F9): ")
        p._raw(b'\xe0 \xe8 \xe9 \xec \xf2 \xf9\n')
        p.text("Raw Euro (80/D5): ")
        p._raw(b'80:\x80 D5:\xd5\n')

        p.text("  0 1 2 3 4 5 6 7 8 9 A B C D E F\n")
        for row in range(8, 16):
            p.text(hex(row)[2:].upper() + " ")
            for col in range(16):
                char_code = row * 16 + col
                p._raw(bytes([char_code]) + b' ')
            p.text("\n")
        p.text("-" * 20 + "\n")
    except Exception as e:
        print(f"Error printing page ID {page_id}: {e}")

def run_debug(ip_address, is_dummy=False):
    print(f"Starting deep encoding debug. Target: {ip_address} (Dummy: {is_dummy})")
    
    try:
        if is_dummy:
            p = Dummy()
        else:
            p = Network(ip_address, port=9100)

        # 1. Hardware Initialization (ESC @)
        p._raw(b'\x1b\x40')

        # 2. Force disable Chinese mode (FS .)
        print("Disabling Chinese mode...")
        p._raw(b'\x1c\x2e')
        
        # Reset International Character Set to USA (ESC R 0)
        # This prevents the printer from replacing certain characters like #, $, @, [, \, ], ^, `, {, |, }, ~
        # which sometimes affects accented characters depending on the printer's firmware.
        p._raw(b'\x1b\x52\x00')

        p.text("=== DEEP ENCODING DEBUG ===\n")
        p.text("This test will try numeric IDs 0-31 and 254-255\n")
        
        # Test common numeric IDs
        for page_id in list(range(20)) + [31, 254, 255]:
            print(f"Testing Page ID {page_id}...")
            print_char_map_numeric(p, page_id)

        p.text("\nEnd of Deep Debug\n")
        p.cut()

        if is_dummy:
            print("\n--- Dummy Output ---")
            output_bytes = p.output
            print(f"Generated {len(output_bytes)} bytes of commands.")
            # For debugging, let's print a snippet of the generated hex
            print("Hex snippet (first 100 bytes):")
            print(output_bytes[:100].hex(' '))

        print("Debug script completed.")

    except Exception as e:
        print(f"Error during debug: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Debug ESC/POS Character Encodings')
    parser.add_argument('--ip', type=str, default='192.168.10.9', help='Printer IP address')
    parser.add_argument('--dummy', action='store_true', help='Run in dummy mode')
    
    args = parser.parse_args()
    
    run_debug(args.ip, args.dummy)
