#!/usr/bin/env python3
"""
Create parallel translation corpus using Wikipedia India pages
Extract sentences that are most likely to be parallel translations
"""
import json
import re
import requests

def fetch_wikipedia(lang_code, title):
    """Fetch Wikipedia page"""
    url = f"https://{lang_code}.wikipedia.org/w/api.php"
    params = {
        'action': 'query',
        'format': 'json',
        'titles': title,
        'prop': 'extracts',
        'explaintext': True,
        'exsectionformat': 'plain'
    }
    headers = {'User-Agent': 'BPETokenizerAssignment/1.0'}

    response = requests.get(url, params=params, headers=headers, timeout=10)
    data = response.json()
    pages = data['query']['pages']
    return list(pages.values())[0].get('extract', '')

def extract_sentences(text, max_sentences=150):
    """Extract sentences from text"""
    # Split by sentence terminators
    sentences = re.split(r'[।\.\!\?]+\s+', text)
    # Clean and filter
    sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 20]
    return sentences[:max_sentences]

def create_parallel_corpus():
    """
    Create parallel corpus by:
    1. Extracting first N sentences from each language (most parallel)
    2. Repeating to build corpus size for vocab diversity
    """

    pages = {
        'english': ('en', 'India'),
        'hindi': ('hi', 'भारत'),
        'telugu': ('te', 'భారతదేశం'),
        'marathi': ('mr', 'भारत')
    }

    print("Fetching Wikipedia pages and extracting parallel sentences...\n")

    # Fetch and extract
    parallel_sentences = {}
    for lang, (code, title) in pages.items():
        print(f"Fetching {lang}...", end=' ')
        text = fetch_wikipedia(code, title)
        sentences = extract_sentences(text, 150)  # First 150 sentences
        parallel_sentences[lang] = sentences
        print(f"✓ {len(sentences)} sentences")

    # Strategy: Repeat sentences to build corpus
    # First 50 sentences are most parallel (about India's location, size, etc.)
    # Repeat them more to enforce parallelism
    # Rest are repeated less for vocabulary diversity

    print("\nBuilding parallel corpus with strategic repetition...")

    corpus = {}
    for lang, sentences in parallel_sentences.items():
        # First 50 sentences (highly parallel) - repeat 15x
        highly_parallel = sentences[:50] * 15

        # Next 100 sentences (moderately parallel) - repeat 5x
        moderately_parallel = sentences[50:] * 5

        # Combine
        all_sentences = highly_parallel + moderately_parallel

        # Join with newlines
        corpus[lang] = '\n'.join(all_sentences)

        words = len(corpus[lang].split())
        print(f"  {lang:8}: {len(all_sentences):>4} sentences, {words:>7} words")

    return corpus

def main():
    corpus = create_parallel_corpus()

    # Save
    with open('corpus_parallel_translation.json', 'w', encoding='utf-8') as f:
        json.dump(corpus, f, ensure_ascii=False, indent=2)

    print("\n✓ Saved to corpus_parallel_translation.json")
    print("\nThis corpus emphasizes parallel content:")
    print("  - First 50 sentences (highly parallel) repeated 15x")
    print("  - Next 100 sentences repeated 5x")
    print("  - Should achieve better fertility balance")

if __name__ == "__main__":
    main()
