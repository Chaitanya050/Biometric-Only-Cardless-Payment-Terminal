#!/bin/bash
# Setup Network Configuration for Apps
# Updates API URLs to use computer's IP address

echo "=========================================="
echo "Network Configuration Setup"
echo "=========================================="
echo ""

# Get computer's IP address
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    IP=$(ifconfig | grep "inet " | grep -v 127.0.0.1 | awk '{print $2}' | head -1)
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    IP=$(hostname -I | awk '{print $1}')
else
    # Windows (Git Bash)
    IP=$(ipconfig | grep "IPv4" | head -1 | awk '{print $14}')
fi

echo "Detected IP address: $IP"
read -p "Is this correct? (y/N): " confirm

if [[ ! $confirm =~ ^[Yy]$ ]]; then
    read -p "Enter your IP address: " IP
fi

echo ""
echo "Updating configuration files..."
echo ""

# Update POS App
POS_FILE="pos-app/app/src/main/java/com/biometric/pos/network/RetrofitClient.kt"
if [ -f "$POS_FILE" ]; then
    # Backup original
    cp "$POS_FILE" "${POS_FILE}.bak"
    
    # Update IP (for Android emulator, use 10.0.2.2; for real device, use actual IP)
    sed -i.tmp "s|http://10.0.2.2:8002/|http://$IP:8002/|g" "$POS_FILE"
    sed -i.tmp "s|http://localhost:8002/|http://$IP:8002/|g" "$POS_FILE"
    
    echo "✅ Updated POS app API URL: http://$IP:8002/"
else
    echo "⚠️  POS app config file not found: $POS_FILE"
fi

# Update Wallet App
WALLET_FILE="wallet-app/lib/services/api_service.dart"
if [ -f "$WALLET_FILE" ]; then
    # Backup original
    cp "$WALLET_FILE" "${WALLET_FILE}.bak"
    
    # Update IP
    sed -i.tmp "s|http://localhost:8001|http://$IP:8001|g" "$WALLET_FILE"
    
    echo "✅ Updated Wallet app API URL: http://$IP:8001"
else
    echo "⚠️  Wallet app config file not found: $WALLET_FILE"
fi

echo ""
echo "=========================================="
echo "✅ Configuration Updated!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Rebuild apps with new configuration"
echo "2. Ensure backend services are running"
echo "3. Ensure phone and computer are on same Wi-Fi network"
echo "4. Install apps on phones"

