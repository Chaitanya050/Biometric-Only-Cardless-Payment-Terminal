#!/bin/bash
# Download ONNX Face Recognition Model

MODEL_DIR="models"
OUTPUT_FILE="$MODEL_DIR/face_recognition.onnx"

echo "=========================================="
echo "ONNX Face Recognition Model Downloader"
echo "=========================================="
echo ""

# Create models directory if it doesn't exist
mkdir -p "$MODEL_DIR"

# Model URL (ArcFace - commonly used face recognition model)
MODEL_URL="https://github.com/onnx/models/raw/main/vision/body_analysis/arcface/model/arcface_r100_v1.onnx"

echo "Downloading ArcFace model..."
echo "URL: $MODEL_URL"
echo "Output: $OUTPUT_FILE"
echo ""

# Check if file already exists
if [ -f "$OUTPUT_FILE" ]; then
    read -p "File $OUTPUT_FILE already exists. Overwrite? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Download cancelled."
        exit 0
    fi
fi

# Download using wget or curl
if command -v wget &> /dev/null; then
    wget -O "$OUTPUT_FILE" "$MODEL_URL"
elif command -v curl &> /dev/null; then
    curl -L -o "$OUTPUT_FILE" "$MODEL_URL"
else
    echo "Error: Neither wget nor curl found. Please install one of them."
    exit 1
fi

# Check if download was successful
if [ -f "$OUTPUT_FILE" ]; then
    FILE_SIZE=$(du -h "$OUTPUT_FILE" | cut -f1)
    echo ""
    echo "✅ Download complete!"
    echo "   File: $OUTPUT_FILE"
    echo "   Size: $FILE_SIZE"
    echo ""
    echo "Next steps:"
    echo "1. Verify the model file"
    echo "2. Update bank-backend/main.py to use EnhancedBiometricService"
    echo "3. Test with sample face images"
else
    echo ""
    echo "❌ Download failed. Please try:"
    echo "1. Check your internet connection"
    echo "2. Download manually from: $MODEL_URL"
    exit 1
fi

