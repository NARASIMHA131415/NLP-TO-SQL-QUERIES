# sql_generator/validator.py
import re
from typing import Dict, List

class SQLValidator:
    """Validate generated SQL queries"""

    DANGEROUS_PATTERNS = [
        r'\bDROP\s+TABLE\b',
        r'\bDROP\s+DATABASE\b',
        r'\bTRUNCATE\b',
        r'\bALTER\s+TABLE\b',
        r';\s*DROP\b',
        r';\s*DELETE\b',
        r'/\*',
        r'\bEXEC\b',
        r'\bEXECUTE\b',
    ]

    def validate(self, query_result: Dict,
                 schema_manager) -> Dict:
        """Validate the generated SQL query"""
        query  = query_result.get("query", "")
        errors   = []
        warnings = []

        # Empty query check
        if not query or query.startswith("--"):
            errors.append("Empty or invalid query generated.")

        # Dangerous pattern check
        for pattern in self.DANGEROUS_PATTERNS:
            if re.search(pattern, query, re.IGNORECASE):
                errors.append(
                    f"Dangerous SQL pattern detected: {pattern}"
                )

        # Unknown table check
        tables_in_query = self._extract_tables(query)
        valid_tables    = schema_manager.get_all_tables()
        for table in tables_in_query:
            if table not in valid_tables:
                errors.append(f"Unknown table: '{table}'")

        # DELETE/UPDATE without WHERE
        q_upper = query.upper()
        if (query_result.get("type") in ["DELETE", "UPDATE"]
                and "WHERE" not in q_upper):
            warnings.append(
                "⚠️ DELETE/UPDATE without WHERE — "
                "affects ALL rows!"
            )

        # SELECT * warning
        if "SELECT *" in q_upper or "SELECT DISTINCT *" in q_upper:
            warnings.append(
                "Consider specifying columns instead of SELECT *"
            )

        return {
            "is_valid":        len(errors) == 0,
            "errors":          errors,
            "warnings":        warnings,
            "sanitized_query": query if len(errors) == 0 else None
        }

    def _extract_tables(self, query: str) -> List[str]:
        """Extract table names from FROM clause"""
        match = re.search(
            r'\bFROM\s+([\w\s,]+?)(?:\bWHERE\b|\bGROUP\b|'
            r'\bORDER\b|\bLIMIT\b|;|$)',
            query, re.IGNORECASE
        )
        if match:
            raw = match.group(1).strip()
            return [t.strip() for t in raw.split(',')]
        return []