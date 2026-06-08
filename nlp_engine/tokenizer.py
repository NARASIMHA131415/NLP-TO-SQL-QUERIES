# nlp_engine/tokenizer.py
import re
from typing import List, Dict

class Tokenizer:
    """Tokenize natural language text"""

    def tokenize(self, text: str) -> List[str]:
        """Split text into tokens"""
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        tokens = text.split()
        return tokens

    def get_ngrams(self, tokens: List[str], n: int) -> List[str]:
        """Generate n-grams from tokens"""
        ngrams = []
        for i in range(len(tokens) - n + 1):
            ngram = ' '.join(tokens[i:i+n])
            ngrams.append(ngram)
        return ngrams

    def tokenize_with_positions(self, text: str) -> List[Dict]:
        """Tokenize and return positions"""
        tokens = []
        for match in re.finditer(r'\S+', text.lower()):
            tokens.append({
                "token": match.group(),
                "start": match.start(),
                "end":   match.end()
            })
        return tokens