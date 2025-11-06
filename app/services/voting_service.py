# app/services/voting_service.py
from __future__ import annotations
from typing import Dict, List, Tuple, Set
from collections import defaultdict
import json

from sqlmodel import Session
from app.repositories.vote_repo import VoteRepository
from app.schemas.vote import CondorcetResult, PairwiseMatrix

class VotingService:
    """
    - Gagnant de Condorcet : bat tous les autres en duel.
    - Fallback Minimax (Simpson) : minimise sa pire défaite.
    """

    def _parse_ballots(self, ballots) -> list[list[str]]:
        out = []
        for b in ballots:
            try:
                out.append(json.loads(b.rankings_json))
            except Exception:
                pass
        return out

    def _candidates_from_ballots(self, rankings: list[list[str]]) -> List[str]:
        s: Set[str] = set()
        for r in rankings:
            s.update(r)
        return sorted(s)

    def _index_map(self, ranking: list[str]) -> dict[str, int]:
        return { code: i for i, code in enumerate(ranking) }

    def _pairwise_counts(self, candidates: list[str], rankings: list[list[str]]) -> Dict[str, Dict[str, int]]:
        wins: Dict[str, Dict[str, int]] = {a:{b:0 for b in candidates if b!=a} for a in candidates}
        for r in rankings:
            idx = self._index_map(r)
            for a in candidates:
                ia = idx.get(a)
                if ia is None: 
                    continue
                for b in candidates:
                    if a == b: 
                        continue
                    ib = idx.get(b)
                    if ib is None:
                        continue
                    if ia < ib:
                        wins[a][b] += 1
        return wins

    def _condorcet_winner(self, candidates: list[str], wins: Dict[str, Dict[str, int]]) -> Tuple[str|None, str]:
        for a in candidates:
            if all(wins[a][b] > wins[b][a] for b in candidates if b != a):
                return a, "condorcet"
        return None, "condorcet"

    def _minimax_winner(self, candidates: list[str], wins: Dict[str, Dict[str, int]]) -> Tuple[str, str, str]:
        worst_defeat: Dict[str, int] = {}
        sum_margins: Dict[str, int] = {}
        for a in candidates:
            margins = []
            for b in candidates:
                if a == b: 
                    continue
                margin = max(wins[b][a] - wins[a][b], 0)
                margins.append(margin)
            worst_defeat[a] = max(margins) if margins else 0
            sum_margins[a] = sum(margins)
        winner = sorted(candidates, key=lambda x: (worst_defeat[x], sum_margins[x], x))[0]
        notes = f"minimax: worst_defeat={worst_defeat[winner]}, sum_margins={sum_margins[winner]}"
        return winner, "minimax", notes

    def compute_result(self, city: str, date_iso: str, ballots) -> CondorcetResult:
        rankings = self._parse_ballots(ballots)
        candidates = self._candidates_from_ballots(rankings)

        wins = self._pairwise_counts(candidates, rankings)
        winner, method = self._condorcet_winner(candidates, wins)
        notes = None
        if not winner and candidates:
            winner, method, notes = self._minimax_winner(candidates, wins)

        return CondorcetResult(
            city=city,
            date=date_iso,
            candidates=candidates,
            winner=winner,
            method=method if candidates else "none",
            pairwise=PairwiseMatrix(wins=wins),
            notes=notes
        )

    def add_ballot_and_compute(self, session: Session, city: str, date_iso: str, rankings: list[str]) -> CondorcetResult:
        repo = VoteRepository(session)
        repo.add_ballot(city, date_iso, rankings)
        ballots = repo.list_ballots(city, date_iso)
        return self.compute_result(city, date_iso, ballots)

    def get_result(self, session: Session, city: str, date_iso: str) -> CondorcetResult:
        repo = VoteRepository(session)
        ballots = repo.list_ballots(city, date_iso)
