# Build and Install Apps on Connected Android Device (PowerShell)
# Usage: .\scripts\build_and_install.ps1 [pos|wallet|both]

param(
    [string]$AppType = "both"
)

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Build and Install Script" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check if device is connected
$devices = adb devices
if ($devices -notmatch "device$") {
    Write-Host "❌ No Android device connected" -ForegroundColor Red
    Write-Host "Please connect your phone via USB and enable USB debugging"
    exit 1
}

Write-Host "✅ Device connected:" -ForegroundColor Green
adb devices
Write-Host ""

# Build and install POS app
if ($AppType -eq "pos" -or $AppType -eq "both") {
    Write-Host "📱 Building POS App..." -ForegroundColor Yellow
    Set-Location pos-app
    
    if (-not (Test-Path "gradlew.bat")) {
        Write-Host "❌ gradlew.bat not found. Please run from project root." -ForegroundColor Red
        exit 1
    }
    
    .\gradlew.bat assembleDebug
    $apkPath = "app\build\outputs\apk\debug\app-debug.apk"
    
    if (Test-Path $apkPath) {
        Write-Host "✅ POS APK built successfully" -ForegroundColor Green
        Write-Host "📲 Installing POS app..." -ForegroundColor Yellow
        adb install -r $apkPath
        Write-Host "✅ POS app installed!" -ForegroundColor Green
    } else {
        Write-Host "❌ POS APK not found at $apkPath" -ForegroundColor Red
    }
    
    Set-Location ..
    Write-Host ""
}

# Build and install Wallet app
if ($AppType -eq "wallet" -or $AppType -eq "both") {
    Write-Host "📱 Building Wallet App..." -ForegroundColor Yellow
    Set-Location wallet-app
    
    if (-not (Get-Command flutter -ErrorAction SilentlyContinue)) {
        Write-Host "❌ Flutter not found. Please install Flutter SDK" -ForegroundColor Red
        exit 1
    }
    
    flutter build apk --debug
    $apkPath = "build\app\outputs\flutter-apk\app-debug.apk"
    
    if (Test-Path $apkPath) {
        Write-Host "✅ Wallet APK built successfully" -ForegroundColor Green
        Write-Host "📲 Installing Wallet app..." -ForegroundColor Yellow
        adb install -r $apkPath
        Write-Host "✅ Wallet app installed!" -ForegroundColor Green
    } else {
        Write-Host "❌ Wallet APK not found at $apkPath" -ForegroundColor Red
    }
    
    Set-Location ..
    Write-Host ""
}

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ Installation Complete!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:"
Write-Host "1. Update API URLs in apps to use your computer's IP"
Write-Host "2. Start backend services"
Write-Host "3. Test the apps on your phones"

