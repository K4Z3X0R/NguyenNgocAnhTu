"""Safety validation for locally reviewed DNS sinkhole suffixes."""

NEVER_BLOCK = {
    "com", "net", "org", "edu", "gov", "mil", "int", "arpa",
    "localhost", "local", "localdomain", "invalid", "test", "example",
}


def validated_sinkhole_domains(domains):
    """Drop bare TLDs, local special-use names and malformed labels."""
    validated = []
    for raw in domains:
        domain = str(raw).strip(".").lower()
        labels = domain.split(".") if domain else []
        if (domain in NEVER_BLOCK or len(labels) < 2 or
                any(not label or len(label) > 63 or label.startswith("-") or label.endswith("-")
                    for label in labels)):
            continue
        if domain not in validated:
            validated.append(domain)
    return validated

