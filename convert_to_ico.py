"""
Helper script to convert an image file to .ico format for use as the application icon.
Supports PNG, JPG, JPEG, and other common image formats.
"""

import os
from PIL import Image

def convert_to_ico(input_path, output_path="icon.ico", sizes=None):
    """
    Convert an image file to .ico format with multiple sizes.
    
    Args:
        input_path: Path to the input image file
        output_path: Path for the output .ico file (default: icon.ico)
        sizes: List of sizes for the .ico file (default: [16, 32, 48, 256])
    """
    if sizes is None:
        sizes = [16, 32, 48, 256]
    
    try:
        # Open the image
        img = Image.open(input_path)
        
        # Convert RGBA if necessary (for transparency support)
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Create a list of images at different sizes
        ico_images = []
        for size in sizes:
            # Resize image maintaining aspect ratio
            resized = img.resize((size, size), Image.Resampling.LANCZOS)
            ico_images.append(resized)
        
        # Save as .ico file with multiple sizes
        ico_images[0].save(
            output_path,
            format='ICO',
            sizes=[(s, s) for s in sizes],
            append_images=ico_images[1:] if len(ico_images) > 1 else []
        )
        
        print(f"✓ Successfully created {output_path}")
        print(f"  Icon sizes: {', '.join(f'{s}x{s}' for s in sizes)}")
        return True
        
    except FileNotFoundError:
        print(f"✗ Error: File '{input_path}' not found.")
        return False
    except Exception as e:
        print(f"✗ Error converting image: {e}")
        print("\nMake sure you have Pillow installed:")
        print("  pip install Pillow")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Image to ICO Converter")
    print("=" * 50)
    print()
    
    # Check if Pillow is installed
    try:
        from PIL import Image
    except ImportError:
        print("✗ Pillow library is not installed.")
        print("\nPlease install it first:")
        print("  pip install Pillow")
        print("\nThen run this script again.")
        exit(1)
    
    # Get input file
    input_file = input("Enter the path to your logo image (PNG, JPG, etc.): ").strip().strip('"')
    
    if not input_file:
        print("No file specified. Exiting.")
        exit(1)
    
    if not os.path.exists(input_file):
        print(f"File not found: {input_file}")
        exit(1)
    
    # Convert
    print(f"\nConverting '{input_file}' to icon.ico...")
    success = convert_to_ico(input_file)
    
    if success:
        print("\n✓ Done! Your icon.ico file is ready.")
        print("  The application will now use this icon when you rebuild it.")
    else:
        print("\n✗ Conversion failed. Please check the error messages above.")

