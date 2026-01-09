#!/usr/bin/env python3
"""
Download ONNX Face Recognition Model
Downloads a pre-trained face recognition model for biometric matching
"""

import os
import sys
import urllib.request
import argparse
from pathlib import Path

# Model URLs (you can add more sources)
MODEL_URLS = {
    "arcface": "https://github.com/onnx/models/raw/main/vision/body_analysis/arcface/model/arcface_r100_v1.onnx",
    "facenet": "https://github.com/timesler/facenet-pytorch/releases/download/v2.0.20180408-102900/20180408-102900.onnx",
    "insightface": "https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip",  # Note: This is a zip
}

def download_file(url: str, output_path: str, chunk_size: int = 8192):
    """Download a file with progress indication"""
    print(f"Downloading from: {url}")
    print(f"Saving to: {output_path}")
    
    try:
        with urllib.request.urlopen(url) as response:
            total_size = int(response.headers.get('Content-Length', 0))
            downloaded = 0
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with open(output_path, 'wb') as f:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    
                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        print(f"\rProgress: {percent:.1f}% ({downloaded}/{total_size} bytes)", end='')
            
            print(f"\n✅ Download complete: {output_path}")
            print(f"   File size: {os.path.getsize(output_path) / (1024*1024):.2f} MB")
            return True
    except Exception as e:
        print(f"\n❌ Download failed: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Download ONNX face recognition model")
    parser.add_argument(
        "--model",
        choices=list(MODEL_URLS.keys()),
        default="arcface",
        help="Model to download (default: arcface)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="models/face_recognition.onnx",
        help="Output file path (default: models/face_recognition.onnx)"
    )
    
    args = parser.parse_args()
    
    url = MODEL_URLS[args.model]
    output_path = Path(args.output)
    
    print("=" * 60)
    print("ONNX Face Recognition Model Downloader")
    print("=" * 60)
    print(f"Model: {args.model}")
    print(f"URL: {url}")
    print(f"Output: {output_path}")
    print("=" * 60)
    print()
    
    # Check if file already exists
    if output_path.exists():
        response = input(f"File {output_path} already exists. Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Download cancelled.")
            return
    
    # Download the model
    success = download_file(url, str(output_path))
    
    if success:
        print("\n✅ Model downloaded successfully!")
        print(f"\nNext steps:")
        print(f"1. Verify the model file: {output_path}")
        print(f"2. Update bank-backend/main.py to use the model:")
        print(f"   from biometric_service_onnx import EnhancedBiometricService")
        print(f"   biometric_service = EnhancedBiometricService(")
        print(f"       onnx_model_path='{output_path}'")
        print(f"   )")
        print(f"3. Test the model with a sample face image")
    else:
        print("\n❌ Download failed. Please try:")
        print("1. Check your internet connection")
        print("2. Try a different model: --model insightface")
        print("3. Download manually from the URL above")
        sys.exit(1)

if __name__ == "__main__":
    main()

