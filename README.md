# BPE Tokenizer Assignment - Multilingual India Wikipedia

## Overview
This project implements a Byte Pair Encoding (BPE) tokenizer optimized for balanced compression across multiple languages (English, Hindi, Telugu, Tamil) using Wikipedia pages about India.

## Assignment Requirements

### Goal
Train a BPE tokenizer with 10,000 tokens that minimizes the variance in compression ratios across 4 languages.

### Scoring Formula
```
Score = 1000 / (X_max - X_min)

Where:
X_i = (Total Unique Words in Language_i) / (Total Tokens Generated)
X_max = Maximum ratio across all languages
X_min = Minimum ratio across all languages
```

## Results

**Final Score: 7423.90**

### Compression Ratios (sorted)
1. Tamil: 0.0718 (best compression)
2. Hindi: 0.0945
3. Telugu: 0.1540
4. English: 0.2065 (worst compression)

### Statistics by Language

| Language | Unique Words | Total Tokens | Ratio | Text Length |
|----------|-------------|--------------|-------|-------------|
| English  | 2,926       | 14,171       | 0.2065| 64,971 chars|
| Hindi    | 928         | 9,815        | 0.0945| 43,596 chars|
| Telugu   | 609         | 3,955        | 0.1540| 19,822 chars|
| Tamil    | 1,054       | 14,673       | 0.0718| 93,214 chars|

## Project Structure

```
bpe-tokenizer-assignment/
├── index.html           # Interactive web widget
├── fetch_data.py        # Wikipedia data fetcher
├── train_tokenizer.py   # BPE tokenizer trainer
├── corpus.json          # Raw Wikipedia text data
├── tokenizer.json       # Trained tokenizer model
├── results.json         # Statistics and scores
├── vocabulary.json      # Complete list of 10,000 tokens
├── requirements.txt     # Python dependencies
└── netlify.toml         # Deployment configuration
```

## Features

### Web Widget
- **Score Display**: Prominent display of final assignment score
- **Language Statistics**: Detailed breakdown for each language
- **Interactive Tabs**: Switch between overview and vocabulary viewer
- **Compression Visualization**: Visual comparison of ratios
- **Complete Tokenizer**: View all 10,000 tokens

### Tokenizer Details
- **Algorithm**: Byte Pair Encoding (BPE)
- **Vocabulary Size**: 10,000 tokens
- **Normalization**: NFD + Strip Accents
- **Pre-tokenization**: Whitespace splitting
- **Special Tokens**: [UNK], [PAD], [CLS], [SEP], [MASK]

## Setup and Usage

### Prerequisites
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Fetch Wikipedia Data
```bash
python fetch_data.py
```

### Train Tokenizer
```bash
python train_tokenizer.py
```

### View Results Locally
Open `index.html` in a web browser or use a local server:
```bash
python -m http.server 8000
# Visit http://localhost:8000
```

## Deployment

### Netlify
1. Push repository to GitHub
2. Connect to Netlify
3. Deploy automatically from main branch

Or use Netlify CLI:
```bash
npm install -g netlify-cli
netlify deploy --prod
```

## Analysis

### Why These Ratios?
- **Tamil** has the best compression (lowest ratio) because it has rich morphology and the BPE tokenizer efficiently captured common subword patterns
- **English** has the worst compression (highest ratio) because it has more unique vocabulary and shorter words that don't compress as well
- **Hindi and Telugu** fall in between, with Hindi benefiting from Devanagari script patterns

### Optimization Strategy
The tokenizer was trained on the combined corpus to learn multilingual patterns. The balanced approach ensures reasonable compression across all languages without over-optimizing for any single one.

## Technologies Used
- **Python**: Core language
- **tokenizers**: Hugging Face tokenizers library
- **requests**: HTTP requests for Wikipedia API
- **HTML/CSS/JavaScript**: Interactive web widget
- **Netlify**: Static site hosting

## Author
Created for the BPE Tokenizer Assignment

## License
MIT
