# 🚀 Quick Deploy Guide - Install Apps on Different Phones (FREE)

## 📱 Method 1: Direct APK Installation (Easiest)

### Step 1: Build APKs

**On Windows:**
```powershell
# POS App
cd pos-app
.\gradlew.bat assembleDebug

# Wallet App  
cd ..\wallet-app
flutter build apk --debug
```

**On Mac/Linux:**
```bash
# POS App
cd pos-app
./gradlew assembleDebug

# Wallet App
cd ../wallet-app
flutter build apk --debug
```

### Step 2: Find APK Files

- **POS APK**: `pos-app/app/build/outputs/apk/debug/app-debug.apk`
- **Wallet APK**: `wallet-app/build/app/outputs/flutter-apk/app-debug.apk`

### Step 3: Transfer to Phones

**Option A: USB Cable**
1. Connect phone to computer
2. Copy APK to phone's Download folder
3. On phone: Settings → Security → Enable "Install Unknown Apps"
4. Open Downloads → Tap APK → Install

**Option B: Email/Cloud**
1. Upload APK to Google Drive
2. Share link with yourself
3. Download on phone
4. Install APK

**Option C: ADB (Fastest)**
```bash
# Install POS app
adb install pos-app/app/build/outputs/apk/debug/app-debug.apk

# Install Wallet app
adb install wallet-app/build/app/outputs/flutter-apk/app-debug.apk
```

---

## 📱 Method 2: Automated Script (Recommended)

### Windows:
```powershell
# Setup network config first
.\scripts\setup_network_config.ps1

# Build and install
.\scripts\build_and_install.ps1 both
```

### Mac/Linux:
```bash
# Setup network config first
bash scripts/setup_network_config.sh

# Build and install
bash scripts/build_and_install.sh both
```

---

## ⚙️ Configure Network (IMPORTANT!)

Since apps run on different phones, they need to connect to your computer's backend.

### Step 1: Find Your Computer's IP

**Windows:**
```powershell
ipconfig
# Look for "IPv4 Address"
```

**Mac/Linux:**
```bash
ifconfig
# or
ip addr show
```

### Step 2: Update App Configuration

Run the network setup script:
```bash
# Windows
.\scripts\setup_network_config.ps1

# Mac/Linux
bash scripts/setup_network_config.sh
```

Or manually update:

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

### Step 3: Start Backend Services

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

**Important**: Use `--host 0.0.0.0` to allow connections from other devices!

---

## 📋 Complete Checklist

- [ ] Enable Developer Options on both phones
  - Settings → About Phone → Tap "Build Number" 7 times
- [ ] Enable USB Debugging
  - Settings → Developer Options → USB Debugging
- [ ] Enable "Install Unknown Apps"
  - Settings → Security → Install Unknown Apps
- [ ] Build POS APK
- [ ] Build Wallet APK
- [ ] Find computer's IP address
- [ ] Update API URLs in apps
- [ ] Start backend services with `--host 0.0.0.0`
- [ ] Install POS app on merchant phone
- [ ] Install Wallet app on customer phone
- [ ] Ensure all devices on same Wi-Fi network
- [ ] Test connection

---

## 🔧 Troubleshooting

### "Can't connect to backend"
- ✅ Check phone and computer on same Wi-Fi
- ✅ Verify backend running with `--host 0.0.0.0`
- ✅ Check firewall allows connections
- ✅ Use computer's IP, not `localhost`

### "Install blocked"
- ✅ Settings → Security → Enable "Unknown Sources"
- ✅ Settings → Apps → Special Access → Install Unknown Apps

### "ADB not detecting phone"
- ✅ Install phone drivers
- ✅ Try different USB cable
- ✅ Enable USB Debugging again
- ✅ Check `adb devices` command

---

## 🎯 Quick Commands Reference

```bash
# Check connected devices
adb devices

# Install APK
adb install app-debug.apk

# Reinstall (if already installed)
adb install -r app-debug.apk

# View logs
adb logcat

# Uninstall app
adb uninstall com.biometric.pos
adb uninstall com.example.wallet_app
```

---

## 📱 Alternative: Wireless Installation

1. Connect phone via USB first
2. Enable wireless debugging:
   ```bash
   adb tcpip 5555
   ```
3. Disconnect USB
4. Connect wirelessly:
   ```bash
   adb connect <PHONE_IP>:5555
   ```
5. Install APK wirelessly:
   ```bash
   adb install app-debug.apk
   ```

---

## ✅ Success!

Once installed:
- **POS App** on merchant phone → Can process payments
- **Wallet App** on customer phone → Can enroll and make payments
- Both connect to your computer's backend
- Test the complete payment flow!

**Remember**: Keep backend services running while testing!

