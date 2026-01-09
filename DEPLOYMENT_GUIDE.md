# 📱 Free Deployment Guide - Install Apps on Different Phones

## 🎯 Quick Start (3 Steps)

### 1. Update IP Address in Apps

**Before building**, update your computer's IP address:

**POS App** - Edit `pos-app/app/src/main/java/com/biometric/pos/network/RetrofitClient.kt`:
```kotlin
private const val BASE_URL = "http://YOUR_IP:8002/"
// Example: http://192.168.1.100:8002/
```

**Wallet App** - Edit `wallet-app/lib/services/api_service.dart`:
```dart
static const String baseUrl = 'http://YOUR_IP:8001';
// Example: http://192.168.1.100:8001
```

**Find Your IP:**
- Windows: `ipconfig` → Look for "IPv4 Address"
- Mac/Linux: `ifconfig` or `ip addr show`

### 2. Build APKs

**POS App:**
```bash
cd pos-app
./gradlew assembleDebug  # Mac/Linux
# or
.\gradlew.bat assembleDebug  # Windows
```

**Wallet App:**
```bash
cd wallet-app
flutter build apk --debug
```

### 3. Install on Phones

**Option A: USB + ADB (Fastest)**
```bash
# Install POS app
adb install pos-app/app/build/outputs/apk/debug/app-debug.apk

# Install Wallet app
adb install wallet-app/build/app/outputs/flutter-apk/app-debug.apk
```

**Option B: Manual Transfer**
1. Copy APK files to phones (USB, email, cloud)
2. On phone: Settings → Security → Enable "Install Unknown Apps"
3. Open APK file → Install

---

## 📋 Detailed Steps

### Prerequisites

1. **Enable Developer Options** on both phones:
   - Settings → About Phone
   - Tap "Build Number" 7 times
   - Go back → Developer Options
   - Enable "USB Debugging"

2. **Enable Unknown Sources**:
   - Settings → Security → Install Unknown Apps
   - Allow for your file manager/browser

3. **Install ADB** (optional, for USB installation):
   - Download: https://developer.android.com/studio/releases/platform-tools
   - Or: `brew install android-platform-tools` (Mac)

### Build Scripts

I've created automated scripts:

**Windows:**
```powershell
# Setup network (updates IP automatically)
.\scripts\setup_network_config.ps1

# Build and install
.\scripts\build_and_install.ps1 both
```

**Mac/Linux:**
```bash
# Setup network
bash scripts/setup_network_config.sh

# Build and install
bash scripts/build_and_install.sh both
```

### Start Backend Services

**Important**: Use `--host 0.0.0.0` to allow connections from phones!

```bash
# Terminal 1 - Bank Backend
cd bank-backend
uvicorn main:app --host 0.0.0.0 --port 8000

# Terminal 2 - Wallet Backend
cd wallet-backend
uvicorn main:app --host 0.0.0.0 --port 8001

# Terminal 3 - POS Backend
cd pos-backend
uvicorn main:app --host 0.0.0.0 --port 8002
```

---

## 🔧 Network Configuration

### Same Wi-Fi Network Required

- ✅ Phone and computer must be on same Wi-Fi network
- ✅ Use computer's local IP (not localhost)
- ✅ Backend must use `--host 0.0.0.0`

### Firewall Settings

**Windows:**
- Allow Python through firewall
- Or temporarily disable firewall for testing

**Mac/Linux:**
```bash
# Allow connections on ports
sudo ufw allow 8000
sudo ufw allow 8001
sudo ufw allow 8002
```

---

## 📱 Installation Methods

### Method 1: ADB (Recommended)

```bash
# Check device connected
adb devices

# Install apps
adb install pos-app/app/build/outputs/apk/debug/app-debug.apk
adb install wallet-app/build/app/outputs/flutter-apk/app-debug.apk
```

### Method 2: USB File Transfer

1. Connect phone via USB
2. Enable "File Transfer" mode
3. Copy APK to phone's Download folder
4. On phone: Open Downloads → Tap APK → Install

### Method 3: Cloud Storage

1. Upload APK to Google Drive/Dropbox
2. Share link
3. Download on phone
4. Install APK

### Method 4: QR Code

```bash
# Generate QR code
python scripts/generate_apk_qr.py app-debug.apk

# Host APK on local server
python -m http.server 8000

# Scan QR code with phone
# Download and install
```

---

## ✅ Testing Checklist

- [ ] Both phones on same Wi-Fi as computer
- [ ] Backend services running with `--host 0.0.0.0`
- [ ] IP address updated in app configs
- [ ] POS app installed on merchant phone
- [ ] Wallet app installed on customer phone
- [ ] Apps can connect to backend (check logs)
- [ ] Test payment flow end-to-end

---

## 🆘 Troubleshooting

### "Can't connect to server"
- ✅ Verify IP address is correct
- ✅ Check phone and computer on same Wi-Fi
- ✅ Ensure backend uses `--host 0.0.0.0`
- ✅ Check firewall settings
- ✅ Test with browser on phone: `http://YOUR_IP:8000/health`

### "Install blocked"
- ✅ Settings → Security → Install Unknown Apps
- ✅ Settings → Apps → Special Access → Install Unknown Apps

### "ADB not working"
- ✅ Install phone drivers
- ✅ Try different USB cable
- ✅ Enable USB Debugging again
- ✅ Check `adb devices` shows device

### "App crashes"
- ✅ Check logs: `adb logcat`
- ✅ Verify API URLs are correct
- ✅ Ensure backend services are running

---

## 🎯 Quick Reference

**APK Locations:**
- POS: `pos-app/app/build/outputs/apk/debug/app-debug.apk`
- Wallet: `wallet-app/build/app/outputs/flutter-apk/app-debug.apk`

**Useful Commands:**
```bash
# Check devices
adb devices

# View logs
adb logcat

# Uninstall
adb uninstall com.biometric.pos
adb uninstall com.example.wallet_app

# Reinstall
adb install -r app-debug.apk
```

---

## 🚀 You're Ready!

Once installed:
- **POS App** → Merchant phone → Process payments
- **Wallet App** → Customer phone → Enroll & pay
- Both connect to your computer's backend
- Test the complete biometric payment flow!

**Remember**: Keep backend services running while testing!

