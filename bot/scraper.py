import re
import httpx
import feedparser
from bs4 import BeautifulSoup
from bot.config import TAMILMV_URL, RSS_FEED_URL, HEADERS, REQUEST_TIMEOUT

# Regex patterns for link extraction
MAGNET_REGEX = re.compile(r"(magnet:\?xt=urn:btih:[a-zA-Z0-9]+)")
# Matches common direct download hosts or generic file links
DIRECT_LINK_REGEX = re.compile(
    r"(https?://(?:www\.)?(?:drive\.google\.com|mega\.nz|gdtot|filepress|hubcloud|pixeldrain|dropapk|1fichier)[^\s\"']+)"
)

async def fetch_latest_posts() -> list[dict]:
    """Fetches and parses the RSS feed, returns a list of basic post info."""
    async with httpx.AsyncClient(headers=HEADERS, timeout=REQUEST_TIMEOUT, follow_redirects=True) as client:
        resp = await client.get(RSS_FEED_URL)
        resp.raise_for_status()
        feed = feedparser.parse(resp.text)

    posts = []
    for entry in feed.entries:
        posts.append({
            "title": entry.title,
            "link": entry.link,
            "published": entry.get("published", ""),
            "summary": entry.get("summary", "")
        })
    return posts

async def extract_links_from_post(post_url: str) -> dict:
    """Scrapes a single 1TamilMV post page for magnet and direct links."""
    async with httpx.AsyncClient(headers=HEADERS, timeout=REQUEST_TIMEOUT, follow_redirects=True) as client:
        resp = await client.get(post_url)
        resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    page_text = soup.get_text(" ", strip=True)
    page_html = str(soup)

    magnets = list(set(MAGNET_REGEX.findall(page_text + " " + page_html)))
    direct_links = list(set(DIRECT_LINK_REGEX.findall(page_html)))

    # Try to find quality/size info from common patterns in the post body
    quality = None
    size = None
    quality_match = re.search(r"(\d{3,4}p)", page_text, re.IGNORECASE)
    size_match = re.search(r"(\d+(?:\.\d+)?\s*(?:GB|MB))", page_text, re.IGNORECASE)
    if quality_match: quality = quality_match.group(1)
    if size_match: size = size_match.group(1)

    return {
        "magnets": magnets,
        "direct_links": direct_links,
        "quality": quality,
        "size": size,
        "source_url": post_url
    }
