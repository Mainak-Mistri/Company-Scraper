import re

# -------------------------------
# Contact Information Extraction
# -------------------------------

def find_emails(text):
    """
    Extract email addresses from visible page text using regex.

    Returns:
    - List of unique email addresses if found
    - ["not_found"] if none are detected
    """
    emails = re.findall(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )
    return list(set(emails)) if emails else ["not_found"]


def find_phones(text):
    """
    Extract phone numbers from text using a loose regex pattern.

    Note:
    - Pattern is intentionally broad to capture international formats
    - May include some noise, but avoids missing valid numbers
    """
    phones = re.findall(
        r"\+?\d[\d\s\-]{8,}\d",
        text
    )
    return list(set(phones)) if phones else ["not_found"]


# -------------------------------
# Social Presence Detection
# -------------------------------

def find_social_links(text):
    """
    Detect presence of common social media platforms.

    Instead of guessing full profile URLs, this function only
    checks whether platform domains appear in page text.
    """
    platforms = [
        "linkedin.com",
        "twitter.com",
        "x.com",
        "youtube.com",
        "instagram.com"
    ]

    return [p for p in platforms if p in text]
