# Setup Network Configuration for Apps (PowerShell)
# Updates API URLs to use computer's IP address

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Network Configuration Setup" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Get computer's IP address
$IP = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.InterfaceAlias -notlike "*Loopback*" -and $_.IPAddress -notlike "169.254.*"} | Select-Object -First 1).IPAddress

Write-Host "Detected IP address: $IP" -ForegroundColor Yellow
$confirm = Read-Host "Is this correct? (y/N)"

if ($confirm -ne "y" -and $confirm -ne "Y") {
    $IP = Read-Host "Enter your IP address"
}

Write-Host ""
Write-Host "Updating configuration files..." -ForegroundColor Yellow
Write-Host ""

# Update POS App
$posFile = "pos-app\app\src\main\java\com\biometric\pos\network\RetrofitClient.kt"
if (Test-Path $posFile) {
    # Backup original
    Copy-Item $posFile "$posFile.bak"
    
    # Update IP
    $content = Get-Content $posFile -Raw
    $content = $content -replace "http://10\.0\.2\.2:8002/", "http://$IP:8002/"
    $content = $content -replace "http://localhost:8002/", "http://$IP:8002/"
    Set-Content $posFile $content
    
    Write-Host "✅ Updated POS app API URL: http://$IP:8002/" -ForegroundColor Green
} else {
    Write-Host "⚠️  POS app config file not found: $posFile" -ForegroundColor Yellow
}

# Update Wallet App
$walletFile = "wallet-app\lib\services\api_service.dart"
if (Test-Path $walletFile) {
    # Backup original
    Copy-Item $walletFile "$walletFile.bak"
    
    # Update IP
    $content = Get-Content $walletFile -Raw
    $content = $content -replace "http://localhost:8001", "http://$IP:8001"
    Set-Content $walletFile $content
    
    Write-Host "✅ Updated Wallet app API URL: http://$IP:8001" -ForegroundColor Green
} else {
    Write-Host "⚠️  Wallet app config file not found: $walletFile" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ Configuration Updated!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:"
Write-Host "1. Rebuild apps with new configuration"
Write-Host "2. Ensure backend services are running"
Write-Host "3. Ensure phone and computer are on same Wi-Fi network"
Write-Host "4. Install apps on phones"

