# nlp_engine/preprocessor.py
import re
from typing import Dict, List

class TextPreprocessor:
    """Preprocess natural language queries"""

    STOP_WORDS = {
        'a', 'an', 'the', 'is', 'are', 'was', 'were',
        'be', 'been', 'being', 'do', 'does', 'did',
        'will', 'would', 'could', 'should', 'may',
        'might', 'can', 'i', 'me', 'my', 'we', 'our',
        'you', 'your', 'it', 'its', 'this', 'that',
        'these', 'those', 'please', 'want', 'need',
        'tell', 'give', 'let', 'know', 'find', 'get'
    }

    OPERATION_SYNONYMS = {
        "show":             "SELECT",
        "display":          "SELECT",
        "list":             "SELECT",
        "find":             "SELECT",
        "get":              "SELECT",
        "fetch":            "SELECT",
        "retrieve":         "SELECT",
        "what":             "SELECT",
        "which":            "SELECT",
        "who":              "SELECT",
        "count":            "COUNT",
        "how many":         "COUNT",
        "number of":        "COUNT",
        "total number":     "COUNT",
        "average":          "AVG",
        "mean":             "AVG",
        "avg":              "AVG",
        "maximum":          "MAX",
        "highest":          "MAX",
        "largest":          "MAX",
        "biggest":          "MAX",
        "most":             "MAX",
        "top":              "MAX",
        "minimum":          "MIN",
        "lowest":           "MIN",
        "smallest":         "MIN",
        "least":            "MIN",
        "total":            "SUM",
        "sum":              "SUM",
        "combined":         "SUM",
        "greater than":     ">",
        "more than":        ">",
        "above":            ">",
        "exceeds":          ">",
        "over":             ">",
        "less than":        "<",
        "below":            "<",
        "under":            "<",
        "fewer than":       "<",
        "equal to":         "=",
        "equals":           "=",
        "between":          "BETWEEN",
        "contains":         "LIKE",
        "order by":         "ORDER BY",
        "sort by":          "ORDER BY",
        "sorted by":        "ORDER BY",
        "ascending":        "ASC",
        "descending":       "DESC",
        "group by":         "GROUP BY",
        "grouped by":       "GROUP BY",
        "per":              "GROUP BY",
        "each":             "GROUP BY",
        "every":            "GROUP BY",
    }

    NUMBER_WORDS = {
        'zero': 0,    'one': 1,      'two': 2,
        'three': 3,   'four': 4,     'five': 5,
        'six': 6,     'seven': 7,    'eight': 8,
        'nine': 9,    'ten': 10,     'twenty': 20,
        'thirty': 30, 'forty': 40,   'fifty': 50,
        'sixty': 60,  'seventy': 70, 'eighty': 80,
        'ninety': 90, 'hundred': 100,'thousand': 1000
    }

    def preprocess(self, text: str) -> Dict:
        """Main preprocessing pipeline"""
        original = text
        text_lower = text.lower().strip()
        cleaned = self._remove_punctuation(text_lower)
        cleaned = self._normalize_numbers(cleaned)

        tokens = cleaned.split()
        filtered_tokens = [
            t for t in tokens
            if t not in self.STOP_WORDS
        ]

        return {
            "original":          original,
            "cleaned":           cleaned,
            "tokens":            tokens,
            "filtered_tokens":   filtered_tokens,
            "detected_operations": self._detect_operations(cleaned),
            "detected_numbers":  self._extract_numbers(cleaned),
            "detected_comparisons": self._extract_comparisons(cleaned)
        }

    def _remove_punctuation(self, text: str) -> str:
        """Remove special characters"""
        return re.sub(r'[^\w\s><=!.]', ' ', text)

    def _normalize_numbers(self, text: str) -> str:
        """Convert number words to digits"""
        for word, num in self.NUMBER_WORDS.items():
            text = re.sub(
                r'\b' + word + r'\b', str(num), text
            )
        return text

    def _detect_operations(self, text: str) -> List[str]:
        """Detect SQL operations in text"""
        operations = []
        for phrase, sql_op in self.OPERATION_SYNONYMS.items():
            if phrase in text and sql_op not in operations:
                operations.append(sql_op)
        return operations

    def _extract_numbers(self, text: str) -> List[float]:
        """Extract all numbers from text"""
        return [
            float(n) for n in re.findall(r'\b\d+\.?\d*\b', text)
        ]

    def _extract_comparisons(self, text: str) -> List[Dict]:
        """Extract comparison operations"""
        comparisons = []
        patterns = [
            (r'(?:greater|more|above|over|exceeds?)'
             r'\s+(?:than\s+)?(\d+\.?\d*)', '>'),
            (r'(?:less|below|under|fewer)'
             r'\s+(?:than\s+)?(\d+\.?\d*)', '<'),
            (r'(?:equal|equals?)'
             r'\s+(?:to\s+)?(\d+\.?\d*)', '='),
            (r'(?:at least)\s+(\d+\.?\d*)', '>='),
            (r'(?:at most)\s+(\d+\.?\d*)', '<='),
            (r'between\s+(\d+\.?\d*)\s+and\s+(\d+\.?\d*)', 'BETWEEN'),
        ]
        for pattern, op in patterns:
            for match in re.finditer(pattern, text):
                comparisons.append({
                    "operator": op,
                    "values": [float(g) for g in match.groups()]
                })
        return comparisons