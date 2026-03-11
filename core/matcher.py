from __future__ import annotations

from rapidfuzz import fuzz


class HotelMatcher:
    def __init__(self, hotels: list[dict]) -> None:
        self.hotels = hotels

    def match(self, query: str) -> dict | None:
        normalized_query = self._normalize(query)

        exact_match = self._exact_match(normalized_query)
        if exact_match:
            return exact_match

        alias_match = self._alias_match(normalized_query)
        if alias_match:
            return alias_match

        fuzzy_match = self._fuzzy_match(normalized_query)
        if fuzzy_match and fuzzy_match["score"] >= 72:
            return fuzzy_match

        return None

    def _exact_match(self, query: str) -> dict | None:
        for hotel in self.hotels:
            if self._normalize(hotel["name"]) == query:
                return {"hotel": hotel, "match_type": "exact", "score": 100.0}
        return None

    def _alias_match(self, query: str) -> dict | None:
        for hotel in self.hotels:
            for alias in hotel.get("aliases", []):
                if self._normalize(alias) == query:
                    return {"hotel": hotel, "match_type": "alias", "score": 96.0}
        return None

    def _fuzzy_match(self, query: str) -> dict | None:
        best_match = None
        best_score = 0.0

        for hotel in self.hotels:
            candidates = [hotel["name"], *hotel.get("aliases", [])]
            for candidate in candidates:
                score = fuzz.WRatio(query, self._normalize(candidate))
                if score > best_score:
                    best_score = score
                    best_match = hotel

        if not best_match:
            return None

        return {"hotel": best_match, "match_type": "fuzzy", "score": float(best_score)}

    @staticmethod
    def _normalize(text: str) -> str:
        return "".join(text.lower().split())
