# Free Deployment Guide - Install Apps on Different Phones

This guide shows you how to deploy the POS app and Wallet app to different phones for free.

## 📱 Option 1: Direct APK Installation (Recommended - Completely Free)

### For POS App (Android)

#### Step 1: Build APK

```bash
cd pos-app

# Debug APK (for testing)
./gradlew assembleDebug

# Release APK (for production)
./gradlew assembleRelease

# APK will be in: app/build/outputs/apk/debug/app-debug.apk
# or: app/build/outputs/apk/release/app-release.apk
```

#### Step 2: Transfer to Phone

**Method A: USB Cable**
1. Connect phone to computer via USB
2. Enable "File Transfer" mode on phone
3. Copy APK file to phone's Download folder
4. On phone, open Downloads and tap the APK file
5. Allow installation from unknown sources if prompted

**Method B: Email/Cloud**
1. Upload APK to Google Drive/Dropbox
2. Share link with yourself
3. Download on phone
4. Install APK

**Method C: ADB (Android Debug Bridge)**
```bash
# Install directly via USB
adb install app/build/outputs/apk/debug/app-debug.apk
```

### For Wallet App (Flutter)

#### Step 1: Build APK

```bash
cd wallet-app

# Debug APK
flutter build apk --debug

# Release APK (smaller, optimized)
flutter build apk --release

# APK will be in: build/app/outputs/flutter-apk/app-debug.apk
# or: build/app/outputs/flutter-apk/app-release.apk
```

#### Step 2: Transfer to Phone

Same methods as POS app above.

---

## 📱 Option 2: Using Android Studio (Free)

### For POS App

1. Open `pos-app` in Android Studio
2. Connect phone via USB
3. Enable USB Debugging on phone:
   - Settings → About Phone → Tap "Build Number" 7 times
   - Settings → Developer Options → Enable "USB Debugging"
4. Click "Run" button (green play icon)
5. Select your phone from device list
6. App installs automatically

### For Wallet App

1. Open `wallet-app` in Android Studio (or VS Code)
2. Connect phone via USB
3. Enable USB Debugging
4. Run: `flutter run` in terminal
5. Select your phone
6. App installs automatically

---

## 📱 Option 3: Wireless Installation (Free)

### Using ADB Wirelessly

```bash
# 1. Connect phone via USB first
adb devices

# 2. Enable wireless debugging
adb tcpip 5555

# 3. Disconnect USB, connect wirelessly
adb connect <PHONE_IP_ADDRESS>:5555

# 4. Install APK wirelessly
adb install app-debug.apk
```

**Find Phone IP:**
- Settings → About Phone → Status → IP Address
- Or: Settings → Wi-Fi → Tap connected network → View IP

---

## 📱 Option 4: QR Code Installation (Free)

### Generate QR Code for APK

```bash
# Install qrcode tool
pip install qrcode[pil]

# Create QR code script
python scripts/generate_apk_qr.py
```

Then:
1. Host APK on free service (GitHub Releases, Firebase Hosting free tier)
2. Generate QR code with download link
3. Scan QR code on phone
4. Download and install

---

## 🔧 Step-by-Step: Complete Setup

### Prerequisites

1. **Enable Developer Options** on Android phones:
   - Settings → About Phone
   - Tap "Build Number" 7 times
   - Go back → Developer Options
   - Enable "USB Debugging"
   - Enable "Install via USB"

2. **Install ADB** (if using command line):
   - Windows: Download [ADB Platform Tools](https://developer.android.com/studio/releases/platform-tools)
   - Mac/Linux: `brew install android-platform-tools` or `sudo apt install adb`

### Build Scripts

I'll create automated build scripts for you.

---

## 📦 Distribution Methods (Free)

### 1. GitHub Releases (Free)
- Upload APK to GitHub Releases
- Share download link
- Anyone can download and install

### 2. Firebase App Distribution (Free Tier)
- 100 testers free
- Easy distribution
- Automatic updates

### 3. Google Drive / Dropbox
- Upload APK
- Share link
- Download on phone

### 4. Local Network Sharing
- Host APK on local web server
- Access via phone browser
- Download and install

---

## 🚀 Quick Commands

### Build Both Apps

```bash
# POS App
cd pos-app
./gradlew assembleDebug
# APK: app/build/outputs/apk/debug/app-debug.apk

# Wallet App
cd wallet-app
flutter build apk --debug
# APK: build/app/outputs/flutter-apk/app-debug.apk
```

### Install via ADB

```bash
# POS App
adb install pos-app/app/build/outputs/apk/debug/app-debug.apk

# Wallet App
adb install wallet-app/build/app/outputs/flutter-apk/app-debug.apk
```

---

## ⚙️ Configuration for Different Phones

### Update API URLs

Since apps will run on different phones, update backend URLs:

**POS App** (`pos-app/app/src/main/java/com/biometric/pos/network/RetrofitClient.kt`):
```kotlin
// For phone on same network
private const val BASE_URL = "http://<YOUR_COMPUTER_IP>:8002/"

// Example: http://192.168.1.100:8002/
```

**Wallet App** (`wallet-app/lib/services/api_service.dart`):
```dart
static const String baseUrl = 'http://<YOUR_COMPUTER_IP>:8001';
// Example: http://192.168.1.100:8001
```

### Find Your Computer's IP

**Windows:**
```powershell
ipconfig
# Look for IPv4 Address
```

**Mac/Linux:**
```bash
ifconfig
# or
ip addr show
```

---

## 🔒 Security Note

For production, use HTTPS. For testing on local network, HTTP is fine.

---

## 📝 Checklist

- [ ] Enable Developer Options on both phones
- [ ] Enable USB Debugging
- [ ] Build APK for POS app
- [ ] Build APK for Wallet app
- [ ] Update API URLs with computer's IP
- [ ] Install POS app on merchant phone
- [ ] Install Wallet app on customer phone
- [ ] Test connection to backend
- [ ] Test payment flow

---

## 🆘 Troubleshooting

### "Install blocked" error
- Settings → Security → Enable "Unknown Sources" or "Install Unknown Apps"

### ADB not detecting phone
- Install phone drivers
- Try different USB cable
- Enable USB Debugging again

### Can't connect to backend
- Ensure phone and computer on same Wi-Fi network
- Check firewall allows connections
- Verify backend is running
- Use computer's local IP, not localhost

### App crashes on startup
- Check logcat: `adb logcat`
- Verify API URLs are correct
- Ensure backend services are running

