import unittest
from datetime import date

from gestor_incidencies.models import IncidentFilters, Priority, SortOrder, Status
from gestor_incidencies.repository import JsonIncidentRepository
from gestor_incidencies.services import IncidentService, IncidentValidationError
from .support import cleanup_test_path, make_test_repo_path


class IncidentServiceTest(unittest.TestCase):
    def test_create_filter_and_close_incident(self) -> None:
        path = make_test_repo_path()
        self.addCleanup(cleanup_test_path, path)
        service = IncidentService(JsonIncidentRepository(path))
        service.create_incident(
            title="No es desa el formulari",
            category="formulari",
            priority=Priority.CRITICAL,
            tags=["UI", "UI", "Dades"],
        )

        filtered = service.list_incidents(
            IncidentFilters(text="formulari", priority=Priority.CRITICAL)
        )

        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].tags, ["ui", "dades"])

        closed = service.close_incident(filtered[0].id)
        self.assertEqual(closed.status, Status.CLOSED)

    def test_rejects_empty_title(self) -> None:
        path = make_test_repo_path()
        self.addCleanup(cleanup_test_path, path)
        service = IncidentService(JsonIncidentRepository(path))
        with self.assertRaises(IncidentValidationError):
            service.create_incident(title="   ")

    def test_normalizes_text_priority_and_creates_open_incident(self) -> None:
        path = make_test_repo_path()
        self.addCleanup(cleanup_test_path, path)
        service = IncidentService(JsonIncidentRepository(path))

        incident = service.create_incident(title="Prioritat des del formulari", priority="alta")

        self.assertEqual(incident.priority, Priority.HIGH)
        self.assertEqual(incident.status, Status.OPEN)
        self.assertEqual(JsonIncidentRepository(path).get(incident.id).priority, Priority.HIGH)


class AdvancedSearchTest(unittest.TestCase):
    """Cerca avancada: filtres combinables, dates i ordenacio."""

    def setUp(self) -> None:
        path = make_test_repo_path()
        self.addCleanup(cleanup_test_path, path)
        self.repository = JsonIncidentRepository(path)
        self.service = IncidentService(self.repository)

        def add(title, category, priority, created, description="", assignee="", status=Status.OPEN):
            incident = self.service.create_incident(
                title=title,
                description=description,
                category=category,
                priority=priority,
                assignee=assignee,
            )
            # Fixem la data de creacio (a migdia UTC per evitar canvis de dia
            # segons el fus horari de qui executa les proves).
            incident.created_at = f"{created}T12:00:00+00:00"
            incident.status = status
            self.repository.update(incident)

        add("Error en iniciar sessió", "Autenticacio", Priority.HIGH, "2026-08-07",
            "Falta missatge", "equip-ui")
        add("La taula no conserva el filtre", "Llistat", Priority.MEDIUM, "2026-11-10",
            "Es perden els registres", "equip-dades", Status.IN_PROGRESS)
        add("Falta confirmació", "autenticacio", Priority.LOW, "2026-11-20",
            "Eliminar sense avís", "equip-ui", Status.CLOSED)
        add("Servidor caigut", "Red", Priority.CRITICAL, "2026-11-30", "Sense connexió", "equip-xarxa")

    def ids(self, **kwargs) -> list[str]:
        return [i.id for i in self.service.list_incidents(IncidentFilters(**kwargs))]

    def test_no_filters_keeps_original_order(self) -> None:
        self.assertEqual(self.ids(), ["INC-0001", "INC-0002", "INC-0003", "INC-0004"])

    def test_text_searches_id_title_description_assignee(self) -> None:
        self.assertEqual(self.ids(text="INC-0003"), ["INC-0003"])
        self.assertEqual(self.ids(text="servidor"), ["INC-0004"])
        self.assertEqual(self.ids(text="registres"), ["INC-0002"])
        self.assertEqual(self.ids(text="equip-ui"), ["INC-0001", "INC-0003"])

    def test_text_ignores_accents_case_and_matches_all_words(self) -> None:
        self.assertEqual(self.ids(text="SESSIO"), ["INC-0001"])
        self.assertEqual(self.ids(text="confirmacio"), ["INC-0003"])
        self.assertEqual(self.ids(text="equip ui falta"), ["INC-0001", "INC-0003"])
        self.assertEqual(self.ids(text="equip-ui servidor"), [])

    def test_category_is_case_insensitive_and_exact(self) -> None:
        self.assertEqual(self.ids(category="AUTENTICACIO"), ["INC-0001", "INC-0003"])
        self.assertEqual(self.ids(category="red"), ["INC-0004"])

    def test_list_categories_has_no_case_duplicates(self) -> None:
        self.assertEqual(self.service.list_categories(), ["Autenticacio", "Llistat", "Red"])

    def test_filters_can_be_combined(self) -> None:
        self.assertEqual(
            self.ids(category="autenticacio", status=Status.CLOSED), ["INC-0003"]
        )
        self.assertEqual(
            self.ids(text="equip-ui", priority=Priority.HIGH, status=Status.OPEN), ["INC-0001"]
        )
        self.assertEqual(
            self.ids(
                category="autenticacio",
                priority=Priority.HIGH,
                status=Status.CLOSED,
            ),
            [],
        )

    def test_creation_date_range_is_inclusive(self) -> None:
        self.assertEqual(
            self.ids(created_from=date(2026, 11, 10), created_to=date(2026, 11, 20)),
            ["INC-0002", "INC-0003"],
        )
        self.assertEqual(self.ids(created_from=date(2026, 11, 21)), ["INC-0004"])
        self.assertEqual(self.ids(created_to=date(2026, 8, 31)), ["INC-0001"])

    def test_reversed_date_range_is_swapped(self) -> None:
        self.assertEqual(
            self.ids(created_from=date(2026, 11, 20), created_to=date(2026, 11, 10)),
            ["INC-0002", "INC-0003"],
        )

    def test_date_combined_with_other_filters(self) -> None:
        self.assertEqual(
            self.ids(created_from=date(2026, 11, 1), category="autenticacio"), ["INC-0003"]
        )

    def test_sorting(self) -> None:
        self.assertEqual(
            self.ids(sort=SortOrder.NEWEST), ["INC-0004", "INC-0003", "INC-0002", "INC-0001"]
        )
        self.assertEqual(
            self.ids(sort=SortOrder.OLDEST), ["INC-0001", "INC-0002", "INC-0003", "INC-0004"]
        )
        self.assertEqual(
            self.ids(sort=SortOrder.PRIORITY), ["INC-0004", "INC-0001", "INC-0002", "INC-0003"]
        )

    def test_sort_applies_after_filtering(self) -> None:
        self.assertEqual(
            self.ids(text="equip-ui", sort=SortOrder.NEWEST), ["INC-0003", "INC-0001"]
        )

    def test_no_results_returns_empty_list(self) -> None:
        self.assertEqual(self.ids(text="inexistent"), [])

    def test_is_active(self) -> None:
        self.assertFalse(IncidentFilters().is_active())
        self.assertFalse(IncidentFilters(sort=SortOrder.NEWEST).is_active())
        self.assertTrue(IncidentFilters(text=" a ").is_active())
        self.assertTrue(IncidentFilters(created_from=date(2026, 1, 1)).is_active())


if __name__ == "__main__":
    unittest.main()
