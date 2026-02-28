import os
import argparse
from pathlib import Path
from io import BytesIO
from PIL import Image
import numpy as np
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def generate_test_pdf(size_mb, output_path):
    """Generate a test PDF of specified size using random images as bulk"""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    c = canvas.Canvas(str(output_path), pagesize=letter)
    
    # Each random image will be ~360KB in the PDF
    # Multiplier to reach target MB
    images_needed = int(size_mb * 2.8)
    
    print(f"Generating {size_mb}MB PDF with ~{images_needed} bulk images...")
    
    for i in range(images_needed):
        c.drawString(100, 750, f"Load Test Document - Page {i + 1}")
        c.drawString(100, 730, f"This is a test document for load testing.")
        c.drawString(100, 710, f"File size target: {size_mb} MB")
        
        # Generate random image (1024x1024)
        # 1024 * 1024 * 3 bytes = 3MB raw, but will be compressed
        # Let's use smaller dimensions to keep it predictable after compression
        # or just save as uncompressed if possible (JPEG adds variability)
        img_data = np.random.randint(0, 255, (512, 512, 3), dtype=np.uint8)
        img = Image.fromarray(img_data)
        
        img_buffer = BytesIO()
        img.save(img_buffer, format='JPEG', quality=95)
        img_buffer.seek(0)
        
        # Draw the image
        from reportlab.lib.utils import ImageReader
        c.drawImage(ImageReader(img_buffer), 50, 50, width=500, height=500)
        
        # Add significantly more text to increase chunk count and stress FAISS
        y = 700
        for j in range(100):
             line_text = f"Sequence {i}-{j}: " + "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * 10
             c.drawString(50, y, line_text)
             y -= 8
             if y < 50:
                 c.showPage()
                 y = 750
             
        c.showPage()
    
    c.save()
    actual_size = output_path.stat().st_size / 1024 / 1024
    print(f"  Generated: {output_path.name} ({actual_size:.2f} MB)")
    return actual_size

def main():
    parser = argparse.ArgumentParser(description="Generate test PDFs for load testing")
    parser.add_argument("--count", type=int, default=10, help="Number of files to generate")
    parser.add_argument("--sizes", type=str, default="5,10,15,20,30,40,50", help="Comma-separated sizes in MB")
    parser.add_argument("--output_dir", type=str, default="test_data/pdfs", help="Output directory")
    
    args = parser.parse_args()
    sizes = [float(s.strip()) for s in args.sizes.split(",")]
    
    os.makedirs(args.output_dir, exist_ok=True)
    
    for i in range(args.count):
        size = sizes[i % len(sizes)]
        suffix = f"_{i+1}" if i >= len(sizes) else ""
        file_name = f"doc_{int(size)}mb{suffix}.pdf"
        output_path = os.path.join(args.output_dir, file_name)
        generate_test_pdf(size, output_path)

if __name__ == "__main__":
    main()
