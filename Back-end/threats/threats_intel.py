import requests

ABUSEIPDB_API_KEY = "your_abuseipdb_api_key"
OTX_API_KEY = "your_alienvault_otx_key"

def query_abuseipdb(ip):
    url = "https://api.abuseipdb.com/api/v2/check"
    headers = {"Key": ABUSEIPDB_API_KEY, "Accept": "application/json"}
    params = {"ipAddress": ip, "maxAgeInDays": 90}
    response = requests.get(url, headers=headers, params=params)
    return response.json()

def query_otx_indicators(ip):
    headers = {"X-OTX-API-KEY": OTX_API_KEY}
    url = f"https://otx.alienvault.com/api/v1/indicators/IPv4/{ip}/general"
    response = requests.get(url, headers=headers)
    return response.json()
