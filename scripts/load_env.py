#!/usr/bin/env python3
"""
Load environment variables from .env file
Usage in Python scripts:
    from scripts.load_env import load_env
    load_env()
"""

import os
from pathlib import Path

def load_env(env_file: str = ".env"):
    """Load environment variables from .env file"""
    env_path = Path(env_file)
    
    if not env_path.exists():
        print(f"⚠️ Warning: {env_file} not found. Using system environment variables.")
        return
    
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            
            # Skip comments and empty lines
            if not line or line.startswith('#'):
                continue
            
            # Parse KEY=VALUE
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                # Remove quotes if present
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                elif value.startswith("'") and value.endswith("'"):
                    value = value[1:-1]
                
                # Set environment variable (don't override existing)
                if key not in os.environ:
                    os.environ[key] = value

if __name__ == "__main__":
    import sys
    env_file = sys.argv[1] if len(sys.argv) > 1 else ".env"
    load_env(env_file)
    print(f"✅ Environment variables loaded from {env_file}")

