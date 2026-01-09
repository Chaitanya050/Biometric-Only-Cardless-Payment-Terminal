#!/bin/bash
# Build and Install Apps on Connected Android Device
# Usage: ./scripts/build_and_install.sh [pos|wallet|both]

set -e

APP_TYPE=${1:-both}

echo "=========================================="
echo "Build and Install Script"
echo "=========================================="
echo ""

# Check if device is connected
if ! adb devices | grep -q "device$"; then
    echo "❌ No Android device connected"
    echo "Please connect your phone via USB and enable USB debugging"
    exit 1
fi

echo "✅ Device connected:"
adb devices
echo ""

# Build and install POS app
if [ "$APP_TYPE" = "pos" ] || [ "$APP_TYPE" = "both" ]; then
    echo "📱 Building POS App..."
    cd pos-app
    
    if [ ! -f "gradlew" ]; then
        echo "❌ gradlew not found. Please run from project root."
        exit 1
    fi
    
    ./gradlew assembleDebug
    APK_PATH="app/build/outputs/apk/debug/app-debug.apk"
    
    if [ -f "$APK_PATH" ]; then
        echo "✅ POS APK built successfully"
        echo "📲 Installing POS app..."
        adb install -r "$APK_PATH"
        echo "✅ POS app installed!"
    else
        echo "❌ POS APK not found at $APK_PATH"
    fi
    
    cd ..
    echo ""
fi

# Build and install Wallet app
if [ "$APP_TYPE" = "wallet" ] || [ "$APP_TYPE" = "both" ]; then
    echo "📱 Building Wallet App..."
    cd wallet-app
    
    if ! command -v flutter &> /dev/null; then
        echo "❌ Flutter not found. Please install Flutter SDK"
        exit 1
    fi
    
    flutter build apk --debug
    APK_PATH="build/app/outputs/flutter-apk/app-debug.apk"
    
    if [ -f "$APK_PATH" ]; then
        echo "✅ Wallet APK built successfully"
        echo "📲 Installing Wallet app..."
        adb install -r "$APK_PATH"
        echo "✅ Wallet app installed!"
    else
        echo "❌ Wallet APK not found at $APK_PATH"
    fi
    
    cd ..
    echo ""
fi

echo "=========================================="
echo "✅ Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Update API URLs in apps to use your computer's IP"
echo "2. Start backend services"
echo "3. Test the apps on your phones"

