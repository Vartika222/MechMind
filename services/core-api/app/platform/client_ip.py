import ipaddress

from fastapi import Request


def client_ip(request: Request, trusted_proxy_hops: int) -> str:
    """The caller's address, as the outermost proxy we trust saw it.

    Each proxy appends the address it received from, so only the last `trusted_proxy_hops`
    entries of X-Forwarded-For are ours. Anything further left was written by the client.
    """
    peer = request.client.host if request.client else "unknown"
    if trusted_proxy_hops == 0:
        return peer
    forwarded = [
        part.strip()
        for header in request.headers.getlist("x-forwarded-for")
        for part in header.split(",")
    ]
    return forwarded[-trusted_proxy_hops] if len(forwarded) >= trusted_proxy_hops else peer


def ip_bucket(address: str) -> str:
    """One bucket per IPv4 address, or per IPv6 /64, since one device can use a whole /64."""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return address
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped:
            return str(ip.ipv4_mapped)
        return str(ipaddress.ip_network((ip, 64), strict=False))
    return str(ip)
