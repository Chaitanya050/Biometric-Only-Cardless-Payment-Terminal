#!/bin/bash
# Setup Environment Variables
# This script helps set up environment variables for development

echo "=========================================="
echo "Biometric Payment System - Environment Setup"
echo "=========================================="
echo ""

# Check if .env exists
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists."
    read -p "Do you want to overwrite it? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled."
        exit 0
    fi
fi

# Copy example file
cp .env.example .env

echo "✅ Created .env file from .env.example"
echo ""
echo "Please update .env with your actual values:"
echo "1. Database credentials"
echo "2. JWT secrets (generate strong random strings)"
echo "3. API URLs"
echo "4. Security settings"
echo ""
echo "To generate secure JWT secrets, run:"
echo "  python -c \"import secrets; print(secrets.token_urlsafe(32))\""
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Run: source .env (or use load_env.py in Python)"
echo "3. Start your services"

