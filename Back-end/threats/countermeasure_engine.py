import redis

r = redis.Redis()

def ban_ip(ip: str):
    r.set(f"banned:{ip}", "1", ex=86400)  # Ban for 1 day
    print(f"[COUNTERMEASURE] IP {ip} banned")

def is_ip_banned(ip: str):
    return r.exists(f"banned:{ip}") == 1
