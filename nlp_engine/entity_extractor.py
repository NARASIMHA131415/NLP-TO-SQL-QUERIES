# nlp_engine/entity_extractor.py
import re
from typing import Dict, List, Optional
from database.schema import SchemaManager

class EntityExtractor:
    """Extract database entities from natural language"""

    def __init__(self, schema_manager: SchemaManager):
        self.schema = schema_manager

    def extract(self, preprocessed: Dict) -> Dict:
        """Extract all entities from preprocessed text"""
        text   = preprocessed["cleaned"]
        tokens = preprocessed["filtered_tokens"]

        tables     = self._extract_tables(text, tokens)
        columns    = self._extract_columns(text, tokens, tables)
        conditions = self._extract_conditions(text)
        ordering   = self._extract_ordering(text)
        grouping   = self._extract_grouping(text)
        limit      = self._extract_limit(text)

        return {
            "tables":     tables,
            "columns":    columns,
            "conditions": conditions,
            "ordering":   ordering,
            "grouping":   grouping,
            "limit":      limit
        }

    def _extract_tables(self, text: str, tokens: List[str]) -> List[str]:
        """Identify which tables are referenced"""
        found_tables = set()

        # Check single tokens
        for token in tokens:
            resolved = self.schema.resolve_table(token)
            if resolved:
                found_tables.add(resolved)

        # Check bigrams (two-word table names)
        words = text.split()
        for i in range(len(words) - 1):
            bigram = f"{words[i]} {words[i+1]}"
            resolved = self.schema.resolve_table(bigram)
            if resolved:
                found_tables.add(resolved)

        # Infer table from column references
        if not found_tables:
            for token in tokens:
                resolved = self.schema.resolve_column(token)
                if resolved:
                    found_tables.add(resolved[0])

        # Default to employees table
        if not found_tables:
            found_tables.add("employees")

        return list(found_tables)

    def _extract_columns(self, text: str, tokens: List[str],
                         tables: List[str]) -> List[Dict]:
        """Identify which columns are referenced"""
        found_columns = []

        # Keywords indicating all columns
        all_keywords = {
            'all', 'everything', 'details', 'info',
            'information', 'entire', 'complete',
            'full', 'record', 'records'
        }

        if any(kw in text for kw in all_keywords):
            for table in tables:
                found_columns.append({
                    "table":  table,
                    "column": "*",
                    "alias":  None
                })
            return found_columns

        # Check single tokens
        for token in tokens:
            resolved = self.schema.resolve_column(token)
            if resolved:
                table_name, col_name = resolved
                if table_name in tables:
                    entry = {
                        "table":  table_name,
                        "column": col_name,
                        "alias":  None
                    }
                    if entry not in found_columns:
                        found_columns.append(entry)

        # Check bigrams
        words = text.split()
        for i in range(len(words) - 1):
            bigram = f"{words[i]} {words[i+1]}"
            resolved = self.schema.resolve_column(bigram)
            if resolved:
                table_name, col_name = resolved
                if table_name in tables:
                    entry = {
                        "table":  table_name,
                        "column": col_name,
                        "alias":  None
                    }
                    if entry not in found_columns:
                        found_columns.append(entry)

        # Default to all columns
        if not found_columns:
            for table in tables:
                found_columns.append({
                    "table":  table,
                    "column": "*",
                    "alias":  None
                })

        return found_columns

    def _extract_conditions(self, text: str) -> List[Dict]:
        """Extract WHERE conditions"""
        conditions = []

        # Numeric conditions
        numeric_patterns = [
            (r'(\w+)\s+(?:greater|more|above|over|exceeds?)'
             r'\s+(?:than\s+)?(\d+\.?\d*)', '>'),
            (r'(\w+)\s+(?:less|below|under|fewer)'
             r'\s+(?:than\s+)?(\d+\.?\d*)', '<'),
            (r'(\w+)\s+(?:equal|equals?)'
             r'\s+(?:to\s+)?(\d+\.?\d*)', '='),
            (r'(\w+)\s+(?:at least)\s+(\d+\.?\d*)', '>='),
            (r'(\w+)\s+(?:at most)\s+(\d+\.?\d*)', '<='),
            (r'(\w+)\s+between\s+(\d+\.?\d*)'
             r'\s+and\s+(\d+\.?\d*)', 'BETWEEN'),
        ]

        for pattern, operator in numeric_patterns:
            for match in re.finditer(pattern, text):
                col_text = match.group(1)
                resolved = self.schema.resolve_column(col_text)
                if resolved:
                    table_name, col_name = resolved
                    if operator == 'BETWEEN':
                        conditions.append({
                            "column":   col_name,
                            "table":    table_name,
                            "operator": "BETWEEN",
                            "value": (
                                float(match.group(2)),
                                float(match.group(3))
                            )
                        })
                    else:
                        conditions.append({
                            "column":   col_name,
                            "table":    table_name,
                            "operator": operator,
                            "value":    float(match.group(2))
                        })

        # String conditions
        string_patterns = [
            (r'(?:department|dept)\s+(?:is|=|equals?)'
             r'\s+["\']?(\w+)["\']?', 'department'),
            (r'(?:city)\s+(?:is|=|equals?)'
             r'\s+["\']?(\w+)["\']?', 'city'),
            (r'(?:in|from)\s+["\']?(\w+)["\']?'
             r'\s+(?:department|dept)', 'department'),
            (r'(?:in|from)\s+["\']?(\w+)["\']?'
             r'\s+(?:city)', 'city'),
        ]

        for pattern, col_hint in string_patterns:
            for match in re.finditer(pattern, text):
                value = match.group(1)
                resolved = self.schema.resolve_column(col_hint)
                if resolved:
                    conditions.append({
                        "column":   resolved[1],
                        "table":    resolved[0],
                        "operator": "=",
                        "value":    f"'{value.capitalize()}'"
                    })

        return conditions

    def _extract_ordering(self, text: str) -> Optional[Dict]:
        """Extract ORDER BY clause"""
        patterns = [
            (r'(?:order|sort|arrange)\s+by\s+(\w+)'
             r'\s*(asc|desc|ascending|descending)?', None),
            (r'(?:highest|top|largest|maximum)\s+(\w+)', 'DESC'),
            (r'(?:lowest|bottom|smallest|minimum)\s+(\w+)', 'ASC'),
        ]

        for pattern, forced_dir in patterns:
            match = re.search(pattern, text)
            if match:
                col_text = match.group(1)
                resolved = self.schema.resolve_column(col_text)
                if resolved:
                    if forced_dir:
                        direction = forced_dir
                    elif (match.lastindex >= 2
                          and match.group(2)):
                        dir_text = match.group(2).lower()
                        direction = ('DESC'
                            if dir_text in ['desc', 'descending']
                            else 'ASC')
                    else:
                        direction = 'ASC'

                    return {
                        "column":    resolved[1],
                        "table":     resolved[0],
                        "direction": direction
                    }
        return None

    def _extract_grouping(self, text: str) -> Optional[Dict]:
        """Extract GROUP BY clause"""
        patterns = [
            r'(?:group|grouped)\s+by\s+(\w+)',
            r'(?:per|each|every)\s+(\w+)',
            r'(\w+)[\s-]+wise',
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                col_text = match.group(1)
                resolved = self.schema.resolve_column(col_text)
                if resolved:
                    return {
                        "column": resolved[1],
                        "table":  resolved[0]
                    }
        return None

    def _extract_limit(self, text: str) -> Optional[int]:
        """Extract LIMIT clause"""
        patterns = [
            r'top\s+(\d+)',
            r'first\s+(\d+)',
            r'limit\s+(\d+)',
            r'only\s+(\d+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return int(match.group(1))
        return None