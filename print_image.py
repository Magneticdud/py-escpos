import argparse
import sys
import os
from escpos.printer import Network, Dummy
from PIL import Image

def scale_image(img_path, target_width):
    """
    Opens an image and resizes it to the target width while maintaining aspect ratio.
    """
    try:
        img = Image.open(img_path)
        
        # Calculate new height
        w_percent = (target_width / float(img.size[0]))
        h_size = int((float(img.size[1]) * float(w_percent)))
        
        # Resize
        # Use Image.Resampling.LANCZOS if available (Pillow >= 9.0), else Image.ANTIALIAS
        if hasattr(Image, 'Resampling'):
            resample_method = Image.Resampling.LANCZOS
        else:
            resample_method = Image.ANTIALIAS
            
        img = img.resize((target_width, h_size), resample_method)
        return img
    except Exception as e:
        print(f"Error processing image: {e}")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description='Print an image adapted to paper width via ESC/POS.')
    parser.add_argument('image_path', type=str, help='Path to the image file to print')
    parser.add_argument('--ip', type=str, default='192.168.10.9', help='Printer IP address (default: 192.168.10.9)')
    parser.add_argument('--width', type=int, default=576, help='Target width in dots (default: 576 for 80mm paper)')
    parser.add_argument('--dummy', action='store_true', help='Run in dummy mode (no physical printer)')
    parser.add_argument('--cut', action='store_true', default=True, help='Cut paper after printing (default: True)')
    parser.add_argument('--no-cut', dest='cut', action='store_false', help='Do not cut paper after printing')

    args = parser.parse_args()

    if not os.path.exists(args.image_path):
        print(f"Error: File not found: {args.image_path}")
        sys.exit(1)

    print(f"Processing image: {args.image_path}")
    print(f"Target width: {args.width} dots")
    
    # Process image
    img = scale_image(args.image_path, args.width)
    print(f"Resized image to: {img.size}")

    print(f"Connecting to printer at {args.ip} (Dummy: {args.dummy})...")
    
    try:
        if args.dummy:
            p = Dummy()
        else:
            p = Network(args.ip, port=9100)
            # Setup profile basics if needed, though arguments handles most logic
            p.profile.media['width']['pixels'] = args.width

        # Print the image
        # verify if 'image' method accepts PIL object (it usually does in python-escpos)
        print("Printing image...")
        p.image(img)

        # Cut
        if args.cut:
            print("Cutting paper...")
            p.cut()

        if args.dummy:
            print(f"Dummy output generated: {len(p.output)} bytes")
            # For debugging, we could save the output
            # with open('dummy_output.bin', 'wb') as f:
            #     f.write(p.output)

        print("Done.")

    except Exception as e:
        print(f"Error during printing: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
