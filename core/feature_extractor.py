import ipaddress
import re
from urllib.parse import urlparse

from core.feature_schema import FEATURE_NAMES


SHORTENING_SERVICES = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "rebrand.ly",
    "cutt.ly",
    "shorturl.at",
    "rb.gy",
    "tiny.cc",
    "lnkd.in",
}

# Common country-code TLDs used for the paper's
# subdomain-counting procedure.
COUNTRY_CODE_TLDS = {
    "uk", "in", "au", "jp", "de", "fr", "ca", "us",
    "cn", "ru", "br", "nz", "za", "sg", "ae", "kr",
    "it", "es", "nl", "ch", "se", "no", "fi", "ie",
}


def get_hostname(url):
    return (urlparse(url).hostname or "").lower().rstrip(".")


def is_ip_address(hostname):
    """
    Detect standard IP addresses and common hexadecimal IPv4 forms.
    """

    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        pass

    # Handle dotted hexadecimal IPv4:
    # Example: 0x58.0xCC.0xCA.0x62
    parts = hostname.split(".")

    if len(parts) == 4:
        try:
            numbers = [
                int(part, 16) if part.lower().startswith("0x")
                else int(part)
                for part in parts
            ]

            if all(0 <= number <= 255 for number in numbers):
                return True

        except ValueError:
            pass

    # Handle integer-form IPv4.
    try:
        if hostname.isdigit():
            value = int(hostname)

            if 0 <= value <= 0xFFFFFFFF:
                return True
    except ValueError:
        pass

    return False


def is_shortening_service(hostname):
    """
    Match a shortening domain or one of its subdomains.
    """

    for service in SHORTENING_SERVICES:
        if hostname == service or hostname.endswith("." + service):
            return True

    return False


def calculate_subdomain_feature(hostname):
    """
    Follow the paper's procedure:
    1. Remove www.
    2. Remove the country-code TLD when recognized.
    3. Count the remaining dots.

    - 1 dot  = Legitimate (1)
    - 2 dots = Suspicious (0)
    - Other  = Phishing (-1)
    """

    parts = hostname.lower().strip(".").split(".")

    if parts and parts[0] == "www":
        parts = parts[1:]

    if len(parts) > 1 and parts[-1] in COUNTRY_CODE_TLDS:
        parts = parts[:-1]

    dot_count = max(0, len(parts) - 1)

    if dot_count == 1:
        return 1

    if dot_count == 2:
        return 0

    return -1


def extract_url_features(url):

    parsed = urlparse(url)
    hostname = get_hostname(url)

    features = {name: None for name in FEATURE_NAMES}

    observed = []
    unavailable = []

    def set_feature(name, value):
        features[name] = value
        observed.append(name)

    # 1. IP Address
    set_feature(
        "having_IP_Address",
        -1 if is_ip_address(hostname) else 1
    )

    # 2. URL Length
    url_length = len(url)

    if url_length < 54:
        value = -1
    elif url_length <= 75:
        value = 0
    else:
        value = 1

    set_feature("URL_Length", value)

    # 3. URL Shortening Service
    set_feature(
        "Shortining_Service",
        -1 if is_shortening_service(hostname) else 1
    )

    # 4. @ Symbol
    set_feature(
        "having_At_Symbol",
        -1 if "@" in url else 1
    )

    # 5. Double Slash Redirecting
    # Ignore the // belonging to the HTTP/HTTPS scheme.
    scheme_separator = url.find("://")

    if scheme_separator != -1:
        path_start = url.find("/", scheme_separator + 3)
        extra_double_slash = (
            path_start != -1 and "//" in url[path_start:]
        )
    else:
        extra_double_slash = "//" in url

    set_feature(
        "double_slash_redirecting",
        -1 if extra_double_slash else 1
    )

    # 6. Prefix/Suffix
    set_feature(
        "Prefix_Suffix",
        -1 if "-" in hostname else 1
    )

    # 7. Subdomain
    set_feature(
        "having_Sub_Domain",
        calculate_subdomain_feature(hostname)
    )

    # 8. HTTPS Token in Domain
    set_feature(
        "HTTPS_token",
        -1 if "https" in hostname else 1
    )

    # Identify features that require webpage/domain information.
    for name in FEATURE_NAMES:
        if features[name] is None:
            unavailable.append(name)

    return {
        "url": url,
        "features": features,
        "observed_features": observed,
        "unavailable_features": unavailable,
        "total_features": len(FEATURE_NAMES),
        "extracted_count": len(observed),
        "unavailable_count": len(unavailable),
        "complete": len(unavailable) == 0
    }