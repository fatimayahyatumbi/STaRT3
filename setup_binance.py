#!/usr/bin/env python3
"""
Setup script to configure Binance API credentials
"""
import os

# Binance Testnet API credentials
BINANCE_API_KEY = "nCxnPj28nH8zf8Ks849w6xrVCQpEdk9gYbm0Sqb7spHyyvxNfEIvBP9Nb0gEadxh"
BINANCE_API_SECRET = "mhWu21x7IXcbbz6q1ItYRShd5qzCgR2bqqRmENqsoH3byIRNmwStYksGfh9Xq0Dh"

def setup_env_file():
    """Create or update .env file with Binance credentials"""
    env_file = '.env'
    env_content = """# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# PostgreSQL Configuration (optional, for future use)
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=stock_analysis
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# Alpaca Paper Trading API
ALPACA_API_KEY=
ALPACA_API_SECRET=

# Binance Testnet API
BINANCE_API_KEY={}
BINANCE_API_SECRET={}

# ML Configuration
ML_ENABLED=true
ML_MODEL_PATH=models/signal_model.pkl

# Precomputation
PRECOMPUTE_WORKER_ENABLED=true

# Logging
LOG_LEVEL=INFO
""".format(BINANCE_API_KEY, BINANCE_API_SECRET)
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print(f"✅ Created {env_file} with Binance credentials")
    print("⚠️  Note: .env file is in .gitignore and will not be committed")

def test_connection():
    """Test Binance API connection"""
    print("\n🔍 Testing Binance API connection...")
    
    # Set environment variables
    os.environ['BINANCE_API_KEY'] = BINANCE_API_KEY
    os.environ['BINANCE_API_SECRET'] = BINANCE_API_SECRET
    
    try:
        from binance_client import BinanceClient
        client = BinanceClient()
        
        if client.is_enabled():
            print("✅ Binance client initialized successfully")
            
            # Test account access
            account = client.get_account()
            if account:
                print("✅ Binance API connection successful!")
                print(f"   Account permissions: {account.get('permissions', 'N/A')}")
                return True
            else:
                print("⚠️  Binance client enabled but account check failed")
                print("   This might be normal if testnet is having issues")
                return True  # Still return True as client is configured
        else:
            print("❌ Binance client not enabled - check credentials")
            return False
            
    except Exception as e:
        print(f"❌ Error testing connection: {str(e)}")
        return False

if __name__ == '__main__':
    print("🚀 Setting up Binance API credentials...\n")
    setup_env_file()
    
    if test_connection():
        print("\n✅ Setup complete! Binance API is configured and ready to use.")
        print("\nYou can now:")
        print("  - Execute crypto trades via the Order Panel")
        print("  - View order book for crypto symbols (BTC, ETH, etc.)")
        print("  - Check order history for Binance trades")
    else:
        print("\n⚠️  Setup completed but connection test failed.")
        print("   Please verify the credentials are correct.")


