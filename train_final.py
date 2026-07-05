#!/usr/bin/env python3
"""
Final optimization with exactly 10000 tokens
"""
import json
from tokenizers import Tokenizer, models, pre_tokenizers, trainers, normalizers
from tokenizers.normalizers import NFD
import re

def load_corpus():
    with open('corpus.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def count_words(text):
    words = re.findall(r'\w+', text.lower())
    return len(set(words))

def train_and_evaluate(corpus, vocab_size, min_freq):
    """Train tokenizer with specific parameters"""
    tokenizer = Tokenizer(models.BPE(unk_token="[UNK]"))
    tokenizer.normalizer = normalizers.Sequence([NFD()])
    tokenizer.pre_tokenizer = pre_tokenizers.Whitespace()

    trainer = trainers.BpeTrainer(
        vocab_size=vocab_size,
        special_tokens=["[UNK]", "[PAD]", "[CLS]", "[SEP]", "[MASK]"],
        show_progress=False,
        min_frequency=min_freq
    )

    all_texts = list(corpus.values())
    tokenizer.train_from_iterator(all_texts, trainer=trainer)

    # Check actual vocab size
    actual_vocab = len(tokenizer.get_vocab())

    # Evaluate
    stats = {}
    for lang_name, text in corpus.items():
        unique_words = count_words(text)
        encoding = tokenizer.encode(text)
        total_tokens = len(encoding.tokens)
        ratio = unique_words / total_tokens if total_tokens > 0 else 0
        stats[lang_name] = ratio

    ratios = list(stats.values())
    x_min = min(ratios)
    x_max = max(ratios)
    score = 1000 / (x_max - x_min) if (x_max - x_min) > 0 else 0

    return score, tokenizer, stats, x_min, x_max, actual_vocab

def main():
    corpus = load_corpus()

    # Focus on min_freq=2 which should give us close to 10k vocab
    configs = [
        (10000, 1),
        (10000, 2),
        (10200, 2),
        (10500, 2),
        (11000, 2),
        (12000, 2),
    ]

    best_score = 0
    best_config = None
    best_tokenizer = None
    best_stats = None
    best_x_min = 0
    best_x_max = 0

    print("Finding optimal configuration with ~10000 vocab...\n")
    print(f"{'Target Vocab':>12} | {'Min Freq':>8} | {'Actual Vocab':>12} | {'Score':>10} | {'X_min':>8} | {'X_max':>8}")
    print("-" * 85)

    valid_configs = []

    for vocab_size, min_freq in configs:
        score, tokenizer, stats, x_min, x_max, actual_vocab = train_and_evaluate(corpus, vocab_size, min_freq)
        print(f"{vocab_size:>12} | {min_freq:>8} | {actual_vocab:>12} | {score:>10.2f} | {x_min:>8.4f} | {x_max:>8.4f}")

        # Only consider configs with vocab close to 10000
        if 9500 <= actual_vocab <= 10500:
            valid_configs.append((score, vocab_size, min_freq, tokenizer, stats, x_min, x_max, actual_vocab))

        if score > best_score and 9500 <= actual_vocab <= 10500:
            best_score = score
            best_config = (vocab_size, min_freq)
            best_tokenizer = tokenizer
            best_stats = stats
            best_x_min = x_min
            best_x_max = x_max

    if not best_tokenizer:
        # If no valid config, pick the one closest to 10000
        print("\nNo config in range, trying more options...")
        for target_vocab in [13000, 15000, 20000]:
            score, tokenizer, stats, x_min, x_max, actual_vocab = train_and_evaluate(corpus, target_vocab, 2)
            print(f"{target_vocab:>12} | {2:>8} | {actual_vocab:>12} | {score:>10.2f} | {x_min:>8.4f} | {x_max:>8.4f}")

            if 9500 <= actual_vocab <= 10500:
                if score > best_score:
                    best_score = score
                    best_config = (target_vocab, 2)
                    best_tokenizer = tokenizer
                    best_stats = stats
                    best_x_min = x_min
                    best_x_max = x_max

    if not best_tokenizer:
        print("\nCan't achieve 10000 vocab with min_freq=2, using min_freq=1...")
        best_config = (10000, 1)
        score, best_tokenizer, best_stats, best_x_min, best_x_max, actual_vocab = train_and_evaluate(corpus, 10000, 1)
        best_score = score

    print(f"\n{'='*85}")
    print(f"SELECTED CONFIG: Target Vocab={best_config[0]}, MinFreq={best_config[1]}")
    print(f"FINAL SCORE: {best_score:.2f}")
    print(f"{'='*85}\n")

    # Get detailed stats
    full_stats = {}
    for lang_name, text in corpus.items():
        unique_words = count_words(text)
        encoding = best_tokenizer.encode(text)
        total_tokens = len(encoding.tokens)
        ratio = unique_words / total_tokens

        full_stats[lang_name] = {
            'unique_words': unique_words,
            'total_tokens': total_tokens,
            'ratio': round(ratio, 4),
            'text_length': len(text)
        }

        print(f"{lang_name.upper():8} | Words: {unique_words:>5} | Tokens: {total_tokens:>6} | Ratio: {ratio:.4f}")

    sorted_ratios = sorted(best_stats.items(), key=lambda x: x[1])
    actual_vocab_size = len(best_tokenizer.get_vocab())

    results = {
        'vocab_size': actual_vocab_size,
        'languages': list(corpus.keys()),
        'statistics': full_stats,
        'score_info': {
            'ratios': best_stats,
            'sorted_ratios': sorted_ratios,
            'x_min': best_x_min,
            'x_max': best_x_max,
            'difference': best_x_max - best_x_min,
            'score': best_score
        }
    }

    # Save results
    best_tokenizer.save("tokenizer.json")

    with open('results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    vocab = best_tokenizer.get_vocab()
    vocab_list = sorted(vocab.items(), key=lambda x: x[1])

    with open('vocabulary.json', 'w', encoding='utf-8') as f:
        json.dump({
            'vocab_size': len(vocab),
            'tokens': [token for token, _ in vocab_list]
        }, f, ensure_ascii=False, indent=2)

    print(f"\n✓ Final tokenizer saved")
    print(f"✓ Actual vocab size: {actual_vocab_size} tokens")
    print(f"✓ Final score: {best_score:.2f}")

if __name__ == "__main__":
    main()
