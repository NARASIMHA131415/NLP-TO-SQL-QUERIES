# sql_generator/optimizer.py
import re

class SQLOptimizer:
    """Optimize generated SQL queries"""

    def optimize(self, query: str) -> str:
        """Apply basic optimizations to SQL query"""
        query = self._add_index_hints(query)
        query = self._clean_whitespace(query)
        return query

    def _add_index_hints(self, query: str) -> str:
        """Placeholder for index optimization hints"""
        return query

    def _clean_whitespace(self, query: str) -> str:
        """Remove extra whitespace"""
        query = re.sub(r'\s+', ' ', query)
        return query.strip()

    def format_query(self, query: str) -> str:
        """Format SQL query for readability"""
        keywords = [
            'SELECT', 'FROM', 'WHERE', 'GROUP BY',
            'ORDER BY', 'HAVING', 'LIMIT', 'JOIN',
            'LEFT JOIN', 'RIGHT JOIN', 'INNER JOIN',
            'AND', 'OR'
        ]
        formatted = query
        for kw in keywords:
            formatted = re.sub(
                r'\b' + kw + r'\b',
                '\n' + kw,
                formatted,
                flags=re.IGNORECASE
            )
        return formatted.strip()