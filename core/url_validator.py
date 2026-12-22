import ipaddress
from urllib.parse import urlparse


def validate_url(url):
    if not isinstance(url, str) or not url.strip():
        return {
            "valid": False,
            "url": None,
            "message": "URL cannot be empty."
        }

    url = url.strip()

    if len(url) > 2048:
        return {
            "valid": False,
            "url": None,
            "message": "URL exceeds the maximum allowed length."
        }

    if any(ord(char) < 32 or ord(char) == 127 for char in url):
        return {
            "valid": False,
            "url": None,
            "message": "URL contains invalid control characters."
        }

    if any(char.isspace() for char in url):
        return {
            "valid": False,
            "url": None,
            "message": "URL cannot contain whitespace."
        }

    try:
        parsed = urlparse(url)

        if not parsed.scheme:
            url = "https://" + url
            parsed = urlparse(url)

        if parsed.scheme.lower() not in ("http", "https"):
            raise ValueError("Only HTTP and HTTPS URLs are supported.")

        if not parsed.hostname:
            raise ValueError("URL must contain a hostname.")

        if "@" in parsed.netloc:
            raise ValueError("URLs containing embedded credentials are not allowed.")

        hostname = parsed.hostname.rstrip(".")

        if not hostname:
            raise ValueError("Invalid hostname.")

        port = parsed.port

        try:
            ip = ipaddress.ip_address(hostname)

            if not ip.is_global:
                raise ValueError(
                    "Private or non-public IP addresses are not allowed."
                )

            if isinstance(ip, ipaddress.IPv6Address):
                normalized_hostname = f"[{ip.compressed}]"
            else:
                normalized_hostname = str(ip)

        except ValueError as error:
            if "not allowed" in str(error):
                raise

            if ":" in hostname:
                raise ValueError("Invalid IP address.")

            if not hostname.isascii():
                hostname = hostname.encode("idna").decode("ascii")

            hostname = hostname.lower()

            if len(hostname) > 253:
                raise ValueError("Hostname is too long.")

            labels = hostname.split(".")

            if len(labels) < 2:
                raise ValueError(
                    "A fully qualified domain name is required."
                )

            for label in labels:
                if (
                    not label
                    or len(label) > 63
                    or label.startswith("-")
                    or label.endswith("-")
                    or not all(
                        char.isalnum() or char == "-"
                        for char in label
                    )
                ):
                    raise ValueError("Invalid hostname format.")

            normalized_hostname = hostname

        normalized_netloc = normalized_hostname

        if port is not None:
            normalized_netloc += f":{port}"

        normalized_url = parsed._replace(
            netloc=normalized_netloc
        ).geturl()

        return {
            "valid": True,
            "url": normalized_url,
            "hostname": hostname,
            "scheme": parsed.scheme.lower(),
            "message": "URL validation successful."
        }

    except (ValueError, UnicodeError) as error:
        return {
            "valid": False,
            "url": None,
            "message": str(error)
        }