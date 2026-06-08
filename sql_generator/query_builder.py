# sql_generator/query_builder.py
from typing import Dict, List, Optional
from nlp_engine.intent_classifier import QueryIntent

class SQLQueryBuilder:
    """Build SQL queries from classified intents and entities"""

    def build(self, intent_info: Dict,
              entities: Dict,
              preprocessed: Dict) -> Dict:
        """Main query building method"""
        primary_intent = intent_info["primary_intent"]

        if primary_intent == QueryIntent.COUNT:
            return self._build_count(
                intent_info, entities, preprocessed
            )
        elif primary_intent == QueryIntent.AGGREGATE:
            return self._build_aggregate(
                intent_info, entities, preprocessed
            )
        elif primary_intent == QueryIntent.INSERT:
            return self._build_insert(entities)
        elif primary_intent == QueryIntent.UPDATE:
            return self._build_update(entities)
        elif primary_intent == QueryIntent.DELETE:
            return self._build_delete(entities)
        else:
            # Default: SELECT
            return self._build_select(
                intent_info, entities, preprocessed
            )

    # ──────────────────────────────────────────────────
    # SELECT
    # ──────────────────────────────────────────────────
    def _build_select(self, intent_info: Dict,
                      entities: Dict,
                      preprocessed: Dict) -> Dict:
        """Build SELECT query"""
        tables      = entities["tables"]
        columns     = entities["columns"]
        conditions  = entities["conditions"]
        ordering    = entities["ordering"]
        grouping    = entities["grouping"]
        limit       = entities["limit"]
        sub_intents = intent_info["sub_intents"]

        # SELECT clause
        distinct = "DISTINCT " if sub_intents.get("has_distinct") else ""
        col_strings = self._format_columns(columns, tables)
        select_clause = f"SELECT {distinct}{', '.join(col_strings)}"

        # FROM clause
        from_clause = f"FROM {', '.join(tables)}"

        # WHERE clause
        where_clause = (
            self._build_where(conditions) if conditions else ""
        )

        # GROUP BY clause
        group_clause = (
            f"GROUP BY {grouping['column']}" if grouping else ""
        )

        # ORDER BY clause
        order_clause = (
            f"ORDER BY {ordering['column']} {ordering['direction']}"
            if ordering else ""
        )

        # LIMIT clause
        limit_clause = f"LIMIT {limit}" if limit else ""

        query = self._assemble(
            select_clause, from_clause,
            where_clause, group_clause,
            order_clause, limit_clause
        )

        return {
            "query": query,
            "type": "SELECT",
            "components": {
                "select":   select_clause,
                "from":     from_clause,
                "where":    where_clause,
                "group_by": group_clause,
                "order_by": order_clause,
                "limit":    limit_clause
            }
        }

    # ──────────────────────────────────────────────────
    # COUNT
    # ──────────────────────────────────────────────────
    def _build_count(self, intent_info: Dict,
                     entities: Dict,
                     preprocessed: Dict) -> Dict:
        """Build COUNT query"""
        tables     = entities["tables"]
        conditions = entities["conditions"]
        grouping   = entities["grouping"]

        if grouping:
            select_clause = (
                f"SELECT {grouping['column']}, "
                f"COUNT(*) as count"
            )
        else:
            select_clause = "SELECT COUNT(*) as count"

        from_clause  = f"FROM {', '.join(tables)}"
        where_clause = (
            self._build_where(conditions) if conditions else ""
        )
        group_clause = (
            f"GROUP BY {grouping['column']}" if grouping else ""
        )

        query = self._assemble(
            select_clause, from_clause,
            where_clause, group_clause
        )

        return {
            "query": query,
            "type":  "COUNT",
            "components": {
                "select":   select_clause,
                "from":     from_clause,
                "where":    where_clause,
                "group_by": group_clause
            }
        }

    # ──────────────────────────────────────────────────
    # AGGREGATE
    # ──────────────────────────────────────────────────
    def _build_aggregate(self, intent_info: Dict,
                         entities: Dict,
                         preprocessed: Dict) -> Dict:
        """Build AVG / SUM / MAX / MIN query"""
        tables     = entities["tables"]
        columns    = entities["columns"]
        conditions = entities["conditions"]
        grouping   = entities["grouping"]
        ordering   = entities["ordering"]
        agg_func   = intent_info.get("aggregate_function", "AVG")

        # Determine the column to aggregate
        agg_col = next(
            (c["column"] for c in columns if c["column"] != "*"),
            "salary"
        )

        agg_alias = f"{agg_func.lower()}_{agg_col}"

        if grouping:
            select_clause = (
                f"SELECT {grouping['column']}, "
                f"{agg_func}({agg_col}) as {agg_alias}"
            )
        else:
            select_clause = (
                f"SELECT {agg_func}({agg_col}) as {agg_alias}"
            )

        from_clause  = f"FROM {', '.join(tables)}"
        where_clause = (
            self._build_where(conditions) if conditions else ""
        )
        group_clause = (
            f"GROUP BY {grouping['column']}" if grouping else ""
        )
        order_clause = (
            f"ORDER BY {agg_alias} {ordering['direction']}"
            if ordering else ""
        )

        query = self._assemble(
            select_clause, from_clause,
            where_clause, group_clause, order_clause
        )

        return {
            "query": query,
            "type":  "AGGREGATE",
            "components": {
                "select":   select_clause,
                "from":     from_clause,
                "where":    where_clause,
                "group_by": group_clause,
                "order_by": order_clause
            }
        }

    # ──────────────────────────────────────────────────
    # INSERT / UPDATE / DELETE
    # ──────────────────────────────────────────────────
    def _build_insert(self, entities: Dict) -> Dict:
        return {
            "query": (
                "-- INSERT requires specific column values.\n"
                "-- Example: INSERT INTO employees "
                "(name, age, department, salary) "
                "VALUES ('Name', 30, 'Dept', 50000);"
            ),
            "type": "INSERT",
            "components": {}
        }

    def _build_update(self, entities: Dict) -> Dict:
        return {
            "query": (
                "-- UPDATE requires specific SET values.\n"
                "-- Example: UPDATE employees "
                "SET salary = 60000 WHERE emp_id = 1;"
            ),
            "type": "UPDATE",
            "components": {}
        }

    def _build_delete(self, entities: Dict) -> Dict:
        tables     = entities["tables"]
        conditions = entities["conditions"]
        where_clause = (
            self._build_where(conditions) if conditions else ""
        )
        parts = [f"DELETE FROM {tables[0]}"]
        if where_clause:
            parts.append(where_clause)
        query = " ".join(parts) + ";"

        return {
            "query": query,
            "type":  "DELETE",
            "components": {"where": where_clause}
        }

    # ──────────────────────────────────────────────────
    # HELPERS
    # ──────────────────────────────────────────────────
    def _format_columns(self, columns: List[Dict],
                        tables: List[str]) -> List[str]:
        """Format columns for SELECT clause"""
        col_strings = []
        multi_table = len(tables) > 1
        seen = set()

        for col in columns:
            if col["column"] == "*":
                if "*" not in seen:
                    col_strings.append("*")
                    seen.add("*")
            else:
                col_str = (
                    f"{col['table']}.{col['column']}"
                    if multi_table
                    else col["column"]
                )
                if col_str not in seen:
                    col_strings.append(col_str)
                    seen.add(col_str)

        return col_strings if col_strings else ["*"]

    def _build_where(self, conditions: List[Dict]) -> str:
        """Build WHERE clause from conditions list"""
        if not conditions:
            return ""

        parts = []
        for cond in conditions:
            col = cond["column"]
            op  = cond["operator"]
            val = cond["value"]

            if op == "BETWEEN":
                v1, v2 = val
                parts.append(f"{col} BETWEEN {v1} AND {v2}")
            elif isinstance(val, str) and val.startswith("'"):
                parts.append(f"{col} {op} {val}")
            else:
                parts.append(f"{col} {op} {val}")

        return "WHERE " + " AND ".join(parts)

    def _assemble(self, *clauses: str) -> str:
        """Assemble non-empty clauses into a SQL query"""
        parts = [c for c in clauses if c]
        return " ".join(parts) + ";"