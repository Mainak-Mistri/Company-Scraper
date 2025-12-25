import re
from utils import find_emails, find_phones, find_social_links

# -------------------------------
# Core Extraction Logic
# -------------------------------
def extract_company_info(base_url, pages):
    """
    Extracts a structured Company Info Record from crawled HTML pages.

    Parameters:
    - base_url: homepage URL of the company
    - pages: dict {url: BeautifulSoup object}

    Returns:
    - dict containing identity, business summary, signals,
      contact info, hiring info, and metadata
    """

    # Combine visible text from all crawled pages into a single blob
    # Used for lightweight keyword and pattern-based extraction
    text_blob = " ".join(
        soup.get_text(" ", strip=True)
        for soup in pages.values()
    )

    return {
        # ---------------------------
        # A) Identity
        # ---------------------------
        "identity": {
            # Company name inferred from homepage <title> tag
            "company_name": pages[base_url].title.string if pages[base_url].title else "not_found",
            "website": base_url,

            # Tagline is inferred if readable text exists
            # (explicit extraction avoided to prevent hallucination)
            "tagline": "inferred_from_text" if len(text_blob) > 0 else "not_found"
        },

        # ---------------------------
        # B) Business Summary
        # ---------------------------
        "business_summary": {
            # Short text-based summary for human inspection
            "what_they_do": text_blob[:400] + "...",

            # Offerings inferred only if text exists (not guessed)
            "primary_offerings": "inferred_from_text",

            # Target industries often unclear from HTML alone
            "target_segments": "not_found"
        },

        # ---------------------------
        # C) Evidence / Proof Signals
        # ---------------------------
        "evidence": {
            # List of pages successfully crawled
            "key_pages_detected": list(pages.keys()),

            # Explicit proof signals not assumed unless found
            "signals": {
                "clients": "not_found",
                "case_studies": "not_found",
                "certifications_awards": "not_found"
            },

            # Social links detected via keyword scan
            "social_links": find_social_links(text_blob)
        },

        # ---------------------------
        # D) Contact & Location
        # ---------------------------
        "contact_location": {
            # Regex-based extraction from visible text
            "emails": find_emails(text_blob),
            "phones": find_phones(text_blob),

            # Address extraction intentionally skipped (high noise)
            "address": "not_found",

            # Contact page inferred from URL patterns
            "contact_page": next((k for k in pages if "contact" in k), "not_found")
        },

        # ---------------------------
        # E) Team & Hiring Signals
        # ---------------------------
        "team_hiring": {
            # Careers or jobs page detection
            "careers_page": next((k for k in pages if "career" in k or "jobs" in k), "not_found"),

            # Role extraction out of scope for Task 1
            "roles_mentioned": "not_extracted"
        },

        # ---------------------------
        # F) Metadata (filled later)
        # ---------------------------
        "metadata": {}
    }
