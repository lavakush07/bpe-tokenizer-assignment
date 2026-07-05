#!/usr/bin/env python3
"""
Fetch Wikipedia pages for India in multiple languages
"""
import requests
from bs4 import BeautifulSoup
import json

# Wikipedia API endpoint
WIKI_API = "https://{}.wikipedia.org/w/api.php"

# Language codes and their Wikipedia domains with page titles
LANGUAGES = {
    'english': ('en', 'India'),
    'hindi': ('hi', 'भारत'),
    'telugu': ('te', 'భారతదేశం'),
    'marathi': ('mr', 'भारत')  # Using Marathi like your friend
}

def fetch_wikipedia_page(lang_code, page_title="India"):
    """Fetch Wikipedia page content for a given language"""
    params = {
        'action': 'query',
        'format': 'json',
        'titles': page_title,
        'prop': 'extracts',
        'explaintext': True,
        'exsectionformat': 'plain'
    }

    url = WIKI_API.format(lang_code)
    headers = {'User-Agent': 'BPETokenizerAssignment/1.0'}
    response = requests.get(url, params=params, headers=headers)

    if response.status_code != 200:
        print(f"Error: HTTP {response.status_code}")
        return None

    data = response.json()

    # Extract page content
    pages = data['query']['pages']
    page_id = list(pages.keys())[0]

    if page_id == '-1':
        print(f"Page not found for language: {lang_code}")
        return None

    content = pages[page_id].get('extract', '')
    return content

def main():
    corpus = {}

    print("Fetching Wikipedia pages...")
    for lang_name, (lang_code, page_title) in LANGUAGES.items():
        print(f"Fetching {lang_name} ({lang_code}): {page_title}...")
        content = fetch_wikipedia_page(lang_code, page_title)

        if content:
            corpus[lang_name] = content
            print(f"  ✓ Fetched {len(content)} characters")
        else:
            print(f"  ✗ Failed to fetch {lang_name}")

    # Save corpus to file
    with open('corpus.json', 'w', encoding='utf-8') as f:
        json.dump(corpus, f, ensure_ascii=False, indent=2)

    print(f"\n✓ Corpus saved to corpus.json")
    print(f"Languages: {', '.join(corpus.keys())}")

if __name__ == "__main__":
    main()
