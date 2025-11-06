"""
Test MYX Finance with correct endpoints from documentation
MYX API: https://api.myx.finance/v2/quote/market/contracts
"""

import requests

PROXIES = {
    'http': 'http://user115323:y8f2ca@194.87.169.198:3093',
    'https': 'http://user115323:y8f2ca@194.87.169.198:3093'
}

def test_myx():
    print("=" * 60)
    print("TEST MYX FINANCE - CORRECT ENDPOINTS")
    print("=" * 60)
    
    # From documentation: GET /v2/quote/market/contracts
    url = "https://api.myx.finance/v2/quote/market/contracts"
    
    headers = {
        'User-Agent': 'Mozilla/5.0',
        'Accept': 'application/json'
    }
    
    print(f"\nTrying: {url}")
    
    try:
        response = requests.get(url, headers=headers, proxies=PROXIES, timeout=15)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"[SUCCESS] Got response!")
            
            if 'data' in data:
                contracts = data['data']
                print(f"Contracts count: {len(contracts)}")
                
                # Find BTC
                for contract in contracts:
                    ticker_id = contract.get('ticker_id', '')
                    if 'BTC' in ticker_id:
                        print(f"\n[BTC FOUND]: {ticker_id}")
                        print(f"Last Price: ${contract.get('last_price')}")
                        print(f"Funding Rate: {contract.get('funding_rate')}")
                        print(f"Next Funding Rate: {contract.get('next_funding_rate')}")
                        print(f"Volume 24h: ${contract.get('target_volume')}")
                        print(f"Open Interest: {contract.get('open_interest')}")
                        
                        # Full data
                        print(f"\nFull data:")
                        for key, value in contract.items():
                            print(f"  {key}: {value}")
                        
                        return True
                
                print(f"\n[INFO] Available tickers:")
                for contract in contracts[:10]:
                    print(f"  {contract.get('ticker_id')}")
            else:
                print(f"Response keys: {data.keys()}")
                
        else:
            print(f"Response: {response.text[:200]}")
            
    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")
    
    return False


if __name__ == "__main__":
    success = test_myx()
    
    print("\n" + "=" * 60)
    print(f"MYX FINANCE: {'SUCCESS' if success else 'FAILED'}")
    print("=" * 60)
