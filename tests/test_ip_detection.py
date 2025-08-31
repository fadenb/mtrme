import pytest
from unittest.mock import MagicMock
import logging

from backend.ip_utils import get_client_ip


def test_get_client_ip_no_headers():
    request = MagicMock()
    request.client.host = "192.168.1.1"
    request.headers = {}
    assert get_client_ip(request, trust_proxy_headers=False) == "192.168.1.1"


def test_get_client_ip_x_forwarded_for_single():
    request = MagicMock()
    request.client.host = "192.168.1.1"
    request.headers = {"X-Forwarded-For": "203.0.113.45"}
    assert get_client_ip(request, trust_proxy_headers=True) == "203.0.113.45"


def test_get_client_ip_x_forwarded_for_multiple():
    request = MagicMock()
    request.client.host = "192.168.1.1"
    request.headers = {"X-Forwarded-For": "203.0.113.45, 10.0.0.1, 172.16.0.1"}
    assert get_client_ip(request, trust_proxy_headers=True) == "203.0.113.45"


def test_get_client_ip_x_real_ip():
    request = MagicMock()
    request.client.host = "192.168.1.1"
    request.headers = {"X-Real-IP": "198.51.100.20"}
    assert get_client_ip(request, trust_proxy_headers=True) == "198.51.100.20"


def test_get_client_ip_x_forwarded_for_preferred_over_x_real_ip():
    request = MagicMock()
    request.client.host = "192.168.1.1"
    request.headers = {"X-Forwarded-For": "203.0.113.45", "X-Real-IP": "198.51.100.20"}
    assert get_client_ip(request, trust_proxy_headers=True) == "203.0.113.45"


def test_get_client_ip_invalid_ip_in_headers(caplog):
    request = MagicMock()
    request.client.host = "192.168.1.1"
    request.headers = {"X-Forwarded-For": "invalid-ip"}
    with caplog.at_level(logging.WARNING):
        assert get_client_ip(request, trust_proxy_headers=True) == "192.168.1.1"
    assert "Invalid IP address in X-Forwarded-For: invalid-ip" in caplog.text


def test_get_client_ip_trust_proxy_headers_false():
    request = MagicMock()
    request.client.host = "192.168.1.1"
    request.headers = {"X-Forwarded-For": "203.0.113.45"}
    assert get_client_ip(request, trust_proxy_headers=False) == "192.168.1.1"


def test_get_client_ip_ipv6():
    request = MagicMock()
    request.client.host = "2001:0db8:85a3:0000:0000:8a2e:0370:7334"
    request.headers = {}
    assert get_client_ip(request, trust_proxy_headers=False) == "2001:0db8:85a3:0000:0000:8a2e:0370:7334"


def test_get_client_ip_ipv6_x_forwarded_for():
    request = MagicMock()
    request.client.host = "192.168.1.1"
    request.headers = {"X-Forwarded-For": "2001:0db8:85a3:0000:0000:8a2e:0370:7334"}
    assert get_client_ip(request, trust_proxy_headers=True) == "2001:0db8:85a3:0000:0000:8a2e:0370:7334"


def test_get_client_ip_no_client_host_and_no_headers(caplog):
    request = MagicMock()
    request.client = None
    request.headers = {}
    with caplog.at_level(logging.WARNING):
        assert get_client_ip(request, trust_proxy_headers=False) is None
    assert "Could not determine client IP address." in caplog.text
