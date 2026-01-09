#!/usr/bin/env python3
"""
Generate QR Code for APK Download
Creates a QR code that can be scanned to download the APK
"""

import qrcode
import os
import sys
from pathlib import Path

def generate_qr_for_apk(apk_path: str, output_path: str = None, download_url: str = None):
    """
    Generate QR code for APK file
    
    Args:
        apk_path: Path to APK file
        output_path: Output path for QR code image (default: apk_name_qr.png)
        download_url: URL where APK is hosted (if None, uses file path)
    """
    apk_file = Path(apk_path)
    
    if not apk_file.exists():
        print(f"❌ APK file not found: {apk_path}")
        return False
    
    # Generate download URL
    if download_url is None:
        # For local network sharing
        print("Enter your computer's IP address (e.g., 192.168.1.100):")
        ip = input("IP: ").strip()
        print("Enter port for local server (default: 8000):")
        port = input("Port [8000]: ").strip() or "8000"
        
        download_url = f"http://{ip}:{port}/{apk_file.name}"
        print(f"\n📝 You'll need to host the APK at: {download_url}")
        print("   You can use: python -m http.server 8000")
    
    # Generate QR code
    if output_path is None:
        output_path = f"{apk_file.stem}_qr.png"
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(download_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(output_path)
    
    print(f"\n✅ QR code generated: {output_path}")
    print(f"   URL: {download_url}")
    print(f"\n📱 To use:")
    print(f"   1. Host APK on local server: python -m http.server 8000")
    print(f"   2. Display QR code on screen")
    print(f"   3. Scan with phone camera")
    print(f"   4. Download and install APK")
    
    return True

def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_apk_qr.py <apk_path> [output_path] [download_url]")
        print("\nExample:")
        print("  python generate_apk_qr.py pos-app/app/build/outputs/apk/debug/app-debug.apk")
        sys.exit(1)
    
    apk_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    download_url = sys.argv[3] if len(sys.argv) > 3 else None
    
    generate_qr_for_apk(apk_path, output_path, download_url)

if __name__ == "__main__":
    try:
        import qrcode
    except ImportError:
        print("❌ qrcode library not installed")
        print("Install with: pip install qrcode[pil]")
        sys.exit(1)
    
    main()

