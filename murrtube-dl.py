import os
import re
import json
import html
import requests
from bs4 import BeautifulSoup
import subprocess
import random
import string
import threading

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

def generate_random_filename():
    random_chars = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(12))
    return f"video_{random_chars}.mp4"

def find_video_url(html_text):
    """Extract video URL from Inertia.js data-page JSON blob."""
    soup = BeautifulSoup(html_text, 'html.parser')
    app_div = soup.find('div', id='app')
    if not app_div or not app_div.get('data-page'):
        return None

    try:
        raw = app_div['data-page']
        unescaped = html.unescape(raw)
        data = json.loads(unescaped)
        # Path: props.medium.hls_url
        medium = data.get('props', {}).get('medium', {})
        return medium.get('hls_url')
    except (json.JSONDecodeError, KeyError, AttributeError) as e:
        print(f"[DEBUG] Failed to parse data-page: {e}")
        return None

def download_video(url):
    try:
        response = session.get(url, timeout=30)

        if response.status_code == 200:
            html_text = response.text

            if "You must be 18 or older" in html_text:
                print(f"Age wall hit on '{url}' — cookie may have expired.")
                return

            video_url = find_video_url(html_text)

            if video_url:
                output_filename = generate_random_filename()
                ffmpeg_command = [
                    "ffmpeg",
                    "-i", video_url,
                    "-c", "copy",
                    "-bsf:a", "aac_adtstoasc",
                    "-user_agent", HEADERS["User-Agent"],
                    "-headers", f"Referer: {HEADERS['Referer']}\r\n",
                    output_filename,
                ]
                subprocess.run(ffmpeg_command)
                print(f"Downloaded '{url}' as '{output_filename}'")
            else:
                print(f"Unable to find a video at '{url}'")
        else:
            print(f"Failed to fetch '{url}'. Status code: {response.status_code}")
    except Exception as e:
        print(f"Error downloading '{url}': {str(e)}")

def bulk_download_video(video_urls, num_threads):
    threads = []
    for i in range(num_threads):
        start = i * len(video_urls) // num_threads
        end = (i + 1) * len(video_urls) // num_threads
        thread = threading.Thread(target=download_video_list, args=(video_urls[start:end],))
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()

def download_video_list(urls):
    for url in urls:
        download_video(url)

print("Script by @RainFemboy on github, repo is 'RainFemboy/murrtube-downloader' let me know if there are any issues.")
print("Patched: Inertia.js data-page parser, age_check cookie, browser headers.")
input_type = input("Enter '1' for a single video URL or '2' for a text file with multiple URLs: ")

if input_type == '1':
    url = input("Enter the URL of the video (ex. https://murrtube.net/v/Example): ")
    download_video(url)
elif input_type == '2':
    file_path = input("Enter the path to the text file containing video URLs (ex. bulk.txt): ")

    try:
        with open(file_path, 'r') as file:
            video_urls = file.read().splitlines()
            num_threads = int(input("Enter the number of concurrent downloads: "))
            bulk_download_video(video_urls, num_threads)
    except FileNotFoundError:
        print(f"The file '{file_path}' was not found.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")
else:
    print("Invalid input. Please enter '1' for a single video URL or '2' for a text file with multiple URLs.")

print("Done.")