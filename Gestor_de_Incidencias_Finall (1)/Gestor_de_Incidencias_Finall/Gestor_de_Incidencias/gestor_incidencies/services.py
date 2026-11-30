from __future__ import annotations

import unicodedata
from dataclasses import replace
from datetime import date, datetime

from .models import Incident, IncidentFilters, Priority, SortOrder, Status
from .repository import JsonIncidentRepository


class IncidentValidationError(ValueError):
    pass


class IncidentService:
    def __init__(self, repository: JsonIncidentRepository) -> None:
        self.repository = repository

    # Pes de cada prioritat per a l'ordenacio «Major prioritat».
    _PRIORITY_RANK = {
        Priority.CRITICAL: 4,
        Priority.HIGH: 3,
        Priority.MEDIUM: 2,
        Priority.LOW: 1,
    }

    def list_incidents(self, filters: IncidentFilters | None = None) -> list[Incident]:
        incidents = self.repository.list_all()
        if filters is None:
            return incidents

        # Cerca per text: cada paraula ha d'apareixer en algun dels camps
        # (AND entre paraules) i s'ignoren majuscules i accents.
        words = self._normalize(filters.text).split()
        if words:
            incidents = [
                incident
                for incident in incidents
                if all(word in self._searchable_text(incident) for word in words)
            ]
        if filters.status:
            incidents = [incident for incident in incidents if incident.status == filters.status]
        if filters.priority:
            incidents = [
                incident for incident in incidents if incident.priority == filters.priority
            ]
        if filters.category:
            wanted = filters.category.strip().casefold()
            incidents = [
                incident for incident in incidents if incident.category.strip().casefold() == wanted
            ]
        if filters.created_from or filters.created_to:
            incidents = self._filter_by_creation_date(
                incidents, filters.created_from, filters.created_to
            )
        return self._sort(incidents, filters.sort)

    def list_categories(self) -> list[str]:
        """Categories realment existents (sense duplicats per majuscules), ordenades."""
        unique: dict[str, str] = {}
        for incident in self.repository.list_all():
            name = incident.category.strip()
            if name:
                unique.setdefault(name.casefold(), name)
        return sorted(unique.values(), key=str.casefold)

    def create_incident(
        self,
        title: str,
        description: str = "",
        category: str = "general",
        priority: Priority | str = Priority.MEDIUM,
        assignee: str = "",
        due_date: str = "",
        tags: list[str] | None = None,
    ) -> Incident:
        clean_title = self._require_text(title, "titol")
        incident = Incident(
            id=self.repository.next_id(),
            title=clean_title,
            description=description.strip(),
            category=category.strip() or "general",
            priority=Priority(priority),
            status=Status.OPEN,
            assignee=assignee.strip(),
            due_date=due_date.strip(),
            tags=self._clean_tags(tags or []),
        )
        return self.repository.add(incident)

    def update_incident(self, incident_id: str, **changes: object) -> Incident:
        incident = self.repository.get(incident_id)
        payload = incident.to_dict()
        payload.update(changes)
        payload["title"] = self._require_text(str(payload["title"]), "titol")
        payload["tags"] = self._clean_tags(list(payload.get("tags", [])))
        updated = Incident.from_dict(payload)
        return self.repository.update(updated)

    def change_status(self, incident_id: str, status: Status) -> Incident:
        incident = self.repository.get(incident_id)
        updated = replace(incident, status=status)
        return self.repository.update(updated)

    def close_incident(self, incident_id: str) -> Incident:
        return self.change_status(incident_id, Status.CLOSED)

    def delete_incident(self, incident_id: str) -> None:
        self.repository.delete(incident_id)

    def stats_by_status(self) -> dict[Status, int]:
        stats = {status: 0 for status in Status}
        for incident in self.repository.list_all():
            stats[incident.status] += 1
        return stats

    def _require_text(self, value: str, field_name: str) -> str:
        clean = value.strip()
        if not clean:
            raise IncidentValidationError(f"El camp {field_name} es obligatori")
        return clean

    def _clean_tags(self, tags: list[str]) -> list[str]:
        cleaned = []
        for tag in tags:
            value = str(tag).strip().lower()
            if value and value not in cleaned:
                cleaned.append(value)
        return cleaned

    # ------------------------------------------------------------------
    # Ajudes de la cerca avancada
    # ------------------------------------------------------------------

    @staticmethod
    def _normalize(value: str) -> str:
        """Minuscules i sense accents: «Sessió» == «sessio»."""
        decomposed = unicodedata.normalize("NFD", value.casefold())
        return "".join(char for char in decomposed if not unicodedata.combining(char))

    def _searchable_text(self, incident: Incident) -> str:
        return self._normalize(
            " ".join(
                [
                    incident.id,
                    incident.title,
                    incident.description,
                    incident.category,
                    incident.assignee,
                    " ".join(incident.tags),
                ]
            )
        )

    @staticmethod
    def _creation_date(incident: Incident) -> date | None:
        try:
            created = datetime.fromisoformat(incident.created_at)
        except ValueError:
            return None
        if created.tzinfo is not None:
            created = created.astimezone()  # a l'hora local de l'usuari
        return created.date()

    def _filter_by_creation_date(
        self, incidents: list[Incident], start: date | None, end: date | None
    ) -> list[Incident]:
        if start and end and start > end:
            start, end = end, start
        result = []
        for incident in incidents:
            created = self._creation_date(incident)
            if created is None:
                continue
            if start and created < start:
                continue
            if end and created > end:
                continue
            result.append(incident)
        return result

    def _sort(self, incidents: list[Incident], order: SortOrder) -> list[Incident]:
        if order == SortOrder.NEWEST:
            return sorted(incidents, key=lambda i: (i.created_at, i.id), reverse=True)
        if order == SortOrder.OLDEST:
            return sorted(incidents, key=lambda i: (i.created_at, i.id))
        if order == SortOrder.PRIORITY:
            # Mes prioritaria primer; a igualtat, la mes recent primer.
            by_recent = sorted(incidents, key=lambda i: i.created_at, reverse=True)
            return sorted(by_recent, key=lambda i: self._PRIORITY_RANK[i.priority], reverse=True)
        return incidents
