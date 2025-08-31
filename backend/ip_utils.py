import ipaddress
import logging
import os
from typing import Optional

from fastapi import Request

logger = logging.getLogger(__name__)



def get_client_ip(request: Request, trust_proxy_headers: Optional[bool] = None) -> Optional[str]:
    """Extracts and validates the client IP from the request.

    Prioritizes X-Forwarded-For, then X-Real-IP, then request.client.host.
    Validates the IP address using ipaddress module.
    """
    _trust_proxy_headers = trust_proxy_headers if trust_proxy_headers is not None else (os.getenv("TRUST_PROXY_HEADERS", "false").lower() == "true")

    if _trust_proxy_headers:
        # Check X-Forwarded-For header
        x_forwarded_for = request.headers.get("X-Forwarded-For")
        if x_forwarded_for:
            # X-Forwarded-For can be a comma-separated list of IPs
            # The client IP is typically the first one (left-most)
            ips = [ip.strip() for ip in x_forwarded_for.split(',')]
            if ips:
                ip_address = ips[0]
                try:
                    ipaddress.ip_address(ip_address)
                    logger.info(f"Client IP from X-Forwarded-For: {ip_address}")
                    return ip_address
                except ValueError:
                    logger.warning(f"Invalid IP address in X-Forwarded-For: {ip_address}")

        # If not found or invalid, check X-Real-IP
        x_real_ip = request.headers.get("X-Real-IP")
        if x_real_ip:
            ip_address = x_real_ip.strip()
            try:
                ipaddress.ip_address(ip_address)
                logger.info(f"Client IP from X-Real-IP: {ip_address}")
                return ip_address
            except ValueError:
                logger.warning(f"Invalid IP address in X-Real-IP: {ip_address}")
                

    # Fallback to request.client.host
    if request.client:
        ip_address = request.client.host
        try:
            ipaddress.ip_address(ip_address)
            logger.info(f"Client IP from request.client.host: {ip_address}")
            return ip_address
        except ValueError:
            logger.warning(f"Invalid IP address in request.client.host: {ip_address}")
            return None
    
    logger.warning("Could not determine client IP address.")
    return None
