# nlp_engine/intent_classifier.py
import re
from enum import Enum
from typing import Dict

class QueryIntent(Enum):
    SELECT    = "SELECT"
    COUNT     = "COUNT"
    AGGREGATE = "AGGREGATE"
    INSERT    = "INSERT"
    UPDATE    = "UPDATE"
    DELETE    = "DELETE"
    UNKNOWN   = "UNKNOWN"

class IntentClassifier:
    """Classify intent of natural language queries"""

    INTENT_PATTERNS = {
        QueryIntent.COUNT: [
            r'\bhow many\b',
            r'\bcount\b',
            r'\bnumber of\b',
            r'\btotal number\b',
            r'\bcount of\b'
        ],
        QueryIntent.AGGREGATE: [
            r'\baverage\b', r'\bmean\b',   r'\bavg\b',
            r'\btotal\b',   r'\bsum\b',
            r'\bmaximum\b', r'\bminimum\b',
            r'\bhighest\b', r'\blowest\b',
            r'\bmax\b',     r'\bmin\b',
            r'\bgreatest\b',r'\bsmallest\b'
        ],
        QueryIntent.SELECT: [
            r'\bshow\b',     r'\bdisplay\b',
            r'\blist\b',     r'\bfind\b',
            r'\bget\b',      r'\bfetch\b',
            r'\bretrieve\b', r'\bwhat\b',
            r'\bwhich\b',    r'\bwho\b',
            r'\bgive\b',     r'\btell\b',
            r'\bselect\b'
        ],
        QueryIntent.INSERT: [
            r'\badd\b',      r'\binsert\b',
            r'\bcreate\b',   r'\bnew\b',
            r'\bregister\b'
        ],
        QueryIntent.UPDATE: [
            r'\bupdate\b',   r'\bchange\b',
            r'\bmodify\b',   r'\bset\b',
            r'\balter\b',    r'\bedit\b'
        ],
        QueryIntent.DELETE: [
            r'\bdelete\b',   r'\bremove\b',
            r'\bdrop\b',     r'\beliminate\b',
            r'\berase\b'
        ]
    }

    AGGREGATE_FUNCTIONS = {
        'average': 'AVG',  'mean': 'AVG',   'avg': 'AVG',
        'total':   'SUM',  'sum':  'SUM',
        'maximum': 'MAX',  'highest': 'MAX', 'max': 'MAX',
        'greatest':'MAX',  'largest': 'MAX', 'top': 'MAX',
        'minimum': 'MIN',  'lowest': 'MIN',  'min': 'MIN',
        'smallest':'MIN',  'least': 'MIN'
    }

    def classify(self, text: str) -> Dict:
        """Classify the intent of a natural language query"""
        text_lower = text.lower()
        intent_scores = {}

        # Score each intent
        for intent, patterns in self.INTENT_PATTERNS.items():
            score = 0
            for pattern in patterns:
                matches = re.findall(pattern, text_lower)
                score += len(matches)
            if score > 0:
                intent_scores[intent] = score

        # Default to SELECT if nothing found
        if not intent_scores:
            primary_intent = QueryIntent.SELECT
        else:
            primary_intent = max(
                intent_scores, key=intent_scores.get
            )

        # Detect aggregate function
        agg_function = None
        if primary_intent == QueryIntent.AGGREGATE:
            for keyword, func in self.AGGREGATE_FUNCTIONS.items():
                if keyword in text_lower:
                    agg_function = func
                    break

        return {
            "primary_intent":     primary_intent,
            "aggregate_function": agg_function,
            "sub_intents":        self._detect_sub_intents(text_lower),
            "confidence":         self._calculate_confidence(
                                      intent_scores, primary_intent),
            "all_scores": {
                k.value: v for k, v in intent_scores.items()
            }
        }

    def _detect_sub_intents(self, text: str) -> Dict:
        """Detect additional query features"""
        return {
            "has_condition": bool(re.search(
                r'\bwhere\b|\bwith\b|\bhaving\b|\bwhose\b|'
                r'\bgreater\b|\bless\b|\bmore\b|\babove\b|'
                r'\bbelow\b|\bequal\b|\bbetween\b', text
            )),
            "has_ordering": bool(re.search(
                r'\border\b|\bsort\b|\bascending\b|'
                r'\bdescending\b|\bhighest\b|\blowest\b|'
                r'\btop\b|\bbottom\b', text
            )),
            "has_grouping": bool(re.search(
                r'\bgroup\b|\bper\b|\beach\b|\bevery\b|'
                r'\bby department\b|\bby city\b|'
                r'\bwise\b|\bbreakdown\b', text
            )),
            "has_limit": bool(re.search(
                r'\btop\s+\d+\b|\bfirst\s+\d+\b|'
                r'\blimit\b|\bonly\s+\d+\b', text
            )),
            "has_join": bool(re.search(
                r'\bjoin\b|\balong with\b|\bcombine\b|'
                r'\band their\b|\bfrom both\b', text
            )),
            "has_distinct": bool(re.search(
                r'\bdistinct\b|\bunique\b|\bdifferent\b', text
            ))
        }

    def _calculate_confidence(self, scores, primary) -> float:
        """Calculate confidence score"""
        if not scores:
            return 0.3
        total = sum(scores.values())
        primary_score = scores.get(primary, 0)
        return min(primary_score / max(total, 1), 1.0)