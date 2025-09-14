from .threat_intel import query_abuseipdb, query_otx_indicators
from logger.live_feed_logger import log_threat

def check_ip_reputation(ip: str):
    abuse_data = query_abuseipdb(ip)
    otx_data = query_otx_indicators(ip)

    score = abuse_data.get("data", {}).get("abuseConfidenceScore", 0)
    malicious = score > 50 or "malicious" in str(otx_data).lower()

    threat_info = {
        "ip": ip,
        "abuse_score": score,
        "otx_tags": otx_data.get("pulse_info", {}).get("tags", []),
        "malicious": malicious
    }

    if malicious:
        log_threat(threat_info)

    return threat_info
