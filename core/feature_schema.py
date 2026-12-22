FEATURE_NAMES = [
    "having_IP_Address",
    "URL_Length",
    "Shortining_Service",
    "having_At_Symbol",
    "double_slash_redirecting",
    "Prefix_Suffix",
    "having_Sub_Domain",
    "SSLfinal_State",
    "Domain_registeration_length",
    "Favicon",
    "port",
    "HTTPS_token",
    "Request_URL",
    "URL_of_Anchor",
    "Links_in_tags",
    "SFH",
    "Submitting_to_email",
    "Abnormal_URL",
    "Redirect",
    "on_mouseover",
    "RightClick",
    "popUpWidnow",
    "Iframe",
    "age_of_domain",
    "DNSRecord",
    "web_traffic",
    "Page_Rank",
    "Google_Index",
    "Links_pointing_to_page",
    "Statistical_report"
]


def validate_feature_schema(features):

    if not isinstance(features, dict):
        raise TypeError("Features must be provided as a dictionary.")

    missing = [
        name for name in FEATURE_NAMES
        if name not in features
    ]

    extra = [
        name for name in features
        if name not in FEATURE_NAMES
    ]

    if missing or extra:

        raise ValueError({
            "missing_features": missing,
            "unexpected_features": extra
        })

    return True


def order_features(features):

    validate_feature_schema(features)

    return [features[name] for name in FEATURE_NAMES]


def get_feature_count():

    return len(FEATURE_NAMES)