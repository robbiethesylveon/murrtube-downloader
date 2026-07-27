import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import json
import html
import re

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Referer": "https://murrtube.net/",
}

session = requests.Session()
session.headers.update(HEADERS)

session.cookies.set(
    "age_check",
    "eyJfcmFpbHMiOnsibWVzc2FnZSI6IklqSXdNall0TURjdE1qWlVNakE2TlRRNk1URXVPVFl3S3pBd09qQXdJZz09IiwiZXhwIjoiMjAyNi0wOC0yNVQyMDo1NDoxMS45NjBaIiwicHVyIjoiY29va2llLmFnZV9jaGVjayJ9fQ%3D%3D--0f369983432ee1e1a920607252ce8e821edc015e",
    domain=".murrtube.net",
    path="/",
)

def extract_video_urls_from_json(data):
    """Recursively search Inertia.js JSON for video URL paths."""
    urls = []
    if isinstance(data, dict):
        for key, value in data.items():
            if key == "url" and isinstance(value, str) and "/v/" in value:
                full_url = urljoin("https://murrtube.net", value)
                if full_url not in urls:
                    urls.append(full_url)
            else:
                urls.extend(extract_video_urls_from_json(value))
    elif isinstance(data, list):
        for item in data:
            urls.extend(extract_video_urls_from_json(item))
    return urls

def find_and_save_video_links(url):
    try:
        response = session.get(url, timeout=30)
        response.raise_for_status()

        if "You must be 18 or older" in response.text:
            print(f"Age wall hit on '{url}' — cookie may have expired.")
            return []

        soup = BeautifulSoup(response.text, 'html.parser')
        app_div = soup.find('div', id='app')

        if app_div and app_div.get('data-page'):
            try:
                raw = app_div['data-page']
                unescaped = html.unescape(raw)
                data = json.loads(unescaped)
                video_links = extract_video_urls_from_json(data)
                return video_links
            except (json.JSONDecodeError, KeyError) as e:
                print(f"[DEBUG] Failed to parse data-page on '{url}': {e}")
                return []
        else:
            print(f"[DEBUG] No Inertia.js data-page found on '{url}'")
            return []

    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch website content: {e}")
        return []

def scan_latest():
    start_page = int(input("Enter the starting page number: "))
    end_page = int(input("Enter the ending page number: "))

    if start_page <= 0 or end_page < start_page:
        print("Invalid page range.")
        return

    video_links = []

    for page in range(start_page, end_page + 1):
        page_url = f"https://murrtube.net/latest?page={page}"
        print(f"Scanning {page_url}...")
        page_video_links = find_and_save_video_links(page_url)
        video_links.extend(page_video_links)

    if video_links:
        with open("latest.txt", "w") as file:
            file.write('\n'.join(video_links))
        print(f"Video links saved to 'latest.txt' ({len(video_links)} links)")
    else:
        print("No video links found on the specified pages.")

def scan_trending():
    start_page = int(input("Enter the starting page number for trending videos: "))
    end_page = int(input("Enter the ending page number for trending videos: "))

    if start_page <= 0 or end_page < start_page:
        print("Invalid page range.")
        return

    video_links = []

    for page in range(start_page, end_page + 1):
        page_url = f"https://murrtube.net/trending?page={page}"
        print(f"Scanning {page_url}...")
        page_video_links = find_and_save_video_links(page_url)
        video_links.extend(page_video_links)

    if video_links:
        with open("trending.txt", "w") as file:
            file.write('\n'.join(video_links))
        print(f"Trending video links saved to 'trending.txt' ({len(video_links)} links)")
    else:
        print("No trending video links found on the specified pages.")

def scan_by_tag():
    tag = input("Enter the tag you want to download: ")
    start_page = int(input(f"Enter the starting page number for tag '{tag}' videos: "))
    end_page = int(input(f"Enter the ending page number for tag '{tag}' videos: "))

    if start_page <= 0 or end_page < start_page:
        print("Invalid page range.")
        return

    video_links = []

    for page in range(start_page, end_page + 1):
        page_url = f"https://murrtube.net/search?q={tag}&page={page}"
        print(f"Scanning {page_url}...")
        page_video_links = find_and_save_video_links(page_url)
        video_links.extend(page_video_links)

    if video_links:
        with open(f"{tag}.txt", "w") as file:
            file.write('\n'.join(video_links))
        print(f"Video links with tag '{tag}' saved to '{tag}.txt' ({len(video_links)} links)")
    else:
        print(f"No video links with tag '{tag}' found on the specified pages.")

def scan_account_videos():
    username = input("Enter the account username: ")
    start_page = int(input("Enter the starting page number: "))
    end_page = int(input("Enter the ending page number: "))

    if start_page <= 0 or end_page < start_page:
        print("Invalid page range.")
        return

    video_links = []

    for page in range(start_page, end_page + 1):
        page_url = f"https://murrtube.net/{username}?page={page}"
        print(f"Scanning {page_url}...")
        page_video_links = find_and_save_video_links(page_url)
        video_links.extend(page_video_links)

    if video_links:
        with open(f"{username}_videos.txt", "w") as file:
            file.write('\n'.join(video_links))
        print(f"Video links for account '{username}' saved to '{username}_videos.txt' ({len(video_links)} links)")
    else:
        print(f"No video links found for account '{username}' on the specified pages.")

def main():
    print("Choose an option:")
    print("1. Scan for latest videos")
    print("2. Scan for trending videos")
    print("3. Scan for videos by tag")
    print("4. Scan for account videos")
    choice = input("Enter your choice (1/2/3/4): ")

    if choice == "1":
        scan_latest()
    elif choice == "2":
        scan_trending()
    elif choice == "3":
        scan_by_tag()
    elif choice == "4":
        scan_account_videos()
    else:
        print("Invalid choice. Please select 1, 2, 3, or 4.")

if __name__ == "__main__":
    main()