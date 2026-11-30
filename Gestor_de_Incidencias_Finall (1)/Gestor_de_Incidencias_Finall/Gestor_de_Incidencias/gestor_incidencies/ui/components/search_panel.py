"""Panel de «Búsqueda avanzada» d'incidencies.

El panell NO coneix ni el servei ni el repositori: nomes recull els criteris
de l'usuari, els empaqueta en un ``IncidentFilters`` (el model que ja existia)
i l'emet amb el senyal ``filtersChanged``. Qui el fa servir (``MainWindow``)
els passa a ``IncidentService.list_incidents`` i mostra el resultat.
"""

from __future__ import annotations

from datetime import date, timedelta

from PySide6.QtCore import QDate, QTimer, Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from ...models import IncidentFilters, Priority, SortOrder, Status


class AdvancedSearchPanel(QFrame):
    """Cercador avancat amb filtres combinables i actualitzacio dinamica."""

    #: S'emet cada cop que canvia algun criteri. Argument: ``IncidentFilters``.
    filtersChanged = Signal(object)

    # Temps d'espera (ms) despres de l'ultima tecla abans de cercar.
    SEARCH_DELAY_MS = 250

    # Claus de les dates rapides
    DATE_ANY = "any"
    DATE_TODAY = "today"
    DATE_7_DAYS = "7d"
    DATE_30_DAYS = "30d"
    DATE_MONTH = "month"
    DATE_CUSTOM = "custom"

    _DATE_LABELS = {
        DATE_ANY: "Cualquier fecha",
        DATE_TODAY: "Hoy",
        DATE_7_DAYS: "Últimos 7 días",
        DATE_30_DAYS: "Últimos 30 días",
        DATE_MONTH: "Este mes",
        DATE_CUSTOM: "Personalizada…",
    }

    _SORT_LABELS = {
        SortOrder.ID: "Por ID",
        SortOrder.NEWEST: "Más recientes",
        SortOrder.OLDEST: "Más antiguas",
        SortOrder.PRIORITY: "Mayor prioridad",
    }

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("searchPanel")

        self._build_ui()
        self._populate_static_combos()
        self._connect_signals()
        self._update_custom_dates_visibility()
        self._update_chips()

    # ------------------------------------------------------------------
    # Construccio de la interficie
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 10, 14, 12)
        root.setSpacing(8)

        # --- Capcalera: titol + comptador de resultats -----------------
        header = QHBoxLayout()
        header.setSpacing(8)
        self.titleLabel = QLabel("Búsqueda avanzada")
        self.titleLabel.setObjectName("searchTitle")
        self.counterLabel = QLabel("")
        self.counterLabel.setObjectName("searchCounter")
        header.addWidget(self.titleLabel)
        header.addStretch(1)
        header.addWidget(self.counterLabel)
        root.addLayout(header)

        # --- Fila 1: text + botons --------------------------------------
        row_text = QHBoxLayout()
        row_text.setSpacing(8)
        self.searchEdit = QLineEdit()
        self.searchEdit.setObjectName("searchEdit")
        self.searchEdit.setClearButtonEnabled(True)
        self.searchEdit.setPlaceholderText(
            "Buscar por ID, título, descripción, responsable o etiqueta…  (Ctrl+F)"
        )
        self.searchButton = QPushButton("Buscar")
        self.searchButton.setObjectName("btnBuscar")
        self.searchButton.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clearButton = QPushButton("Limpiar filtros")
        self.clearButton.setObjectName("btnLimpiar")
        self.clearButton.setCursor(Qt.CursorShape.PointingHandCursor)
        row_text.addWidget(self.searchEdit, 1)
        row_text.addWidget(self.searchButton)
        row_text.addWidget(self.clearButton)
        root.addLayout(row_text)

        # --- Fila 2: filtres (cada columna = etiqueta + desplegable) -----
        self.categoryCombo = QComboBox()
        self.priorityCombo = QComboBox()
        self.statusCombo = QComboBox()
        self.dateCombo = QComboBox()
        self.sortCombo = QComboBox()

        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(3)
        fields = [
            ("Categoría", self.categoryCombo),
            ("Prioridad", self.priorityCombo),
            ("Estado", self.statusCombo),
            ("Fecha de creación", self.dateCombo),
            ("Ordenar por", self.sortCombo),
        ]
        for column, (text, combo) in enumerate(fields):
            label = QLabel(text)
            label.setObjectName("fieldLabel")
            combo.setObjectName(f"filterCombo{column}")
            combo.setMinimumContentsLength(8)
            combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            grid.addWidget(label, 0, column)
            grid.addWidget(combo, 1, column)
            grid.setColumnStretch(column, 1)
        root.addLayout(grid)

        # --- Fila 3: interval de dates (nomes visible a «Personalizada») -
        self.customDatesWidget = QWidget()
        custom = QHBoxLayout(self.customDatesWidget)
        custom.setContentsMargins(0, 0, 0, 0)
        custom.setSpacing(8)
        today = QDate.currentDate()
        self.fromEdit = self._make_date_edit(today.addDays(-30))
        self.toEdit = self._make_date_edit(today)
        from_label = QLabel("Desde")
        from_label.setObjectName("fieldLabel")
        to_label = QLabel("Hasta")
        to_label.setObjectName("fieldLabel")
        custom.addWidget(from_label)
        custom.addWidget(self.fromEdit)
        custom.addWidget(to_label)
        custom.addWidget(self.toEdit)
        custom.addStretch(1)
        root.addWidget(self.customDatesWidget)

        # --- Fila 4: «chips» dels filtres actius --------------------------
        self.chipsWidget = QWidget()
        self.chipsLayout = QHBoxLayout(self.chipsWidget)
        self.chipsLayout.setContentsMargins(0, 0, 0, 0)
        self.chipsLayout.setSpacing(6)
        root.addWidget(self.chipsWidget)

    @staticmethod
    def _make_date_edit(initial: QDate) -> QDateEdit:
        edit = QDateEdit()
        edit.setCalendarPopup(True)
        edit.setDisplayFormat("dd/MM/yyyy")
        edit.setDate(initial)
        return edit

    def _populate_static_combos(self) -> None:
        # Els valors surten dels enums reals del projecte, no estan escrits a mà.
        self.priorityCombo.addItem("Todas", None)
        for priority in Priority:
            self.priorityCombo.addItem(self._pretty(priority.value), priority)

        self.statusCombo.addItem("Todos", None)
        for status in Status:
            self.statusCombo.addItem(self._pretty(status.value), status)

        for key, text in self._DATE_LABELS.items():
            self.dateCombo.addItem(text, key)

        for order, text in self._SORT_LABELS.items():
            self.sortCombo.addItem(text, order)

        self.categoryCombo.addItem("Todas", None)

    def _connect_signals(self) -> None:
        # Escriure: cerca dinamica amb un petit retard (debounce).
        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(self.SEARCH_DELAY_MS)
        self._debounce.timeout.connect(self._emit_filters)
        self.searchEdit.textChanged.connect(lambda _text: self._debounce.start())

        # Intro o boto «Buscar»: cerca immediata.
        self.searchEdit.returnPressed.connect(self._emit_now)
        self.searchButton.clicked.connect(self._emit_now)

        # Els desplegables apliquen el filtre a l'instant.
        for combo in (
            self.categoryCombo,
            self.priorityCombo,
            self.statusCombo,
            self.sortCombo,
        ):
            combo.currentIndexChanged.connect(lambda _index: self._emit_now())
        self.dateCombo.currentIndexChanged.connect(self._on_date_mode_changed)

        self.fromEdit.dateChanged.connect(lambda _d: self._emit_now())
        self.toEdit.dateChanged.connect(lambda _d: self._emit_now())

        self.clearButton.clicked.connect(self.clear_filters)

    # ------------------------------------------------------------------
    # API publica
    # ------------------------------------------------------------------

    def filters(self) -> IncidentFilters:
        """Construeix l'``IncidentFilters`` amb l'estat actual dels controls."""
        start, end = self._date_range()
        return IncidentFilters(
            text=self.searchEdit.text().strip(),
            status=self.statusCombo.currentData(),
            priority=self.priorityCombo.currentData(),
            category=self.categoryCombo.currentData() or "",
            created_from=start,
            created_to=end,
            sort=self.sortCombo.currentData() or SortOrder.ID,
        )

    def set_categories(self, categories: list[str]) -> None:
        """Actualitza el desplegable amb les categories reals de les dades.

        Conserva la seleccio actual si la categoria encara existeix. No emet
        cap senyal: qui crida decideix quan refrescar la taula.
        """
        current = self.categoryCombo.currentData()
        self.categoryCombo.blockSignals(True)
        self.categoryCombo.clear()
        self.categoryCombo.addItem("Todas", None)
        for name in categories:
            self.categoryCombo.addItem(name, name)
        index = self.categoryCombo.findData(current) if current else 0
        self.categoryCombo.setCurrentIndex(max(index, 0))
        self.categoryCombo.blockSignals(False)
        self._update_chips()

    def set_result_count(self, shown: int, total: int) -> None:
        if self.filters().is_active():
            self.counterLabel.setText(f"{shown} de {total} incidencias")
        else:
            self.counterLabel.setText(f"{total} incidencias")

    def focus_search(self) -> None:
        self.searchEdit.setFocus(Qt.FocusReason.ShortcutFocusReason)
        self.searchEdit.selectAll()

    def clear_filters(self) -> None:
        """Restableix TODOS los criterios y emite una sola actualizacion."""
        self._debounce.stop()
        self._set_signals_blocked(True)
        try:
            self.searchEdit.clear()
            for combo in (
                self.categoryCombo,
                self.priorityCombo,
                self.statusCombo,
                self.dateCombo,
                self.sortCombo,
            ):
                combo.setCurrentIndex(0)
            today = QDate.currentDate()
            self.fromEdit.setDate(today.addDays(-30))
            self.toEdit.setDate(today)
        finally:
            self._set_signals_blocked(False)
        self._update_custom_dates_visibility()
        self._emit_now()

    # ------------------------------------------------------------------
    # Logica interna
    # ------------------------------------------------------------------

    def _set_signals_blocked(self, blocked: bool) -> None:
        for widget in (
            self.searchEdit,
            self.categoryCombo,
            self.priorityCombo,
            self.statusCombo,
            self.dateCombo,
            self.sortCombo,
            self.fromEdit,
            self.toEdit,
        ):
            widget.blockSignals(blocked)

    def _on_date_mode_changed(self, _index: int) -> None:
        self._update_custom_dates_visibility()
        self._emit_now()

    def _update_custom_dates_visibility(self) -> None:
        self.customDatesWidget.setVisible(self.dateCombo.currentData() == self.DATE_CUSTOM)

    def _date_range(self) -> tuple[date | None, date | None]:
        mode = self.dateCombo.currentData()
        today = date.today()
        if mode == self.DATE_TODAY:
            return today, today
        if mode == self.DATE_7_DAYS:
            return today - timedelta(days=6), today
        if mode == self.DATE_30_DAYS:
            return today - timedelta(days=29), today
        if mode == self.DATE_MONTH:
            return today.replace(day=1), today
        if mode == self.DATE_CUSTOM:
            start = self.fromEdit.date().toPython()
            end = self.toEdit.date().toPython()
            if start > end:  # si l'usuari les posa al reves, les girem
                start, end = end, start
            return start, end
        return None, None

    def _emit_now(self) -> None:
        self._debounce.stop()
        self._emit_filters()

    def _emit_filters(self) -> None:
        self._update_chips()
        self.filtersChanged.emit(self.filters())

    # ------------------------------------------------------------------
    # «Chips» de filtres actius (cada un es pot clicar per treure'l)
    # ------------------------------------------------------------------

    @staticmethod
    def _pretty(value: str) -> str:
        return value.replace("_", " ").capitalize()

    def _active_chips(self) -> list[tuple[str, callable]]:
        chips: list[tuple[str, callable]] = []
        text = self.searchEdit.text().strip()
        if text:
            shown = text if len(text) <= 22 else text[:21] + "…"
            chips.append((f"Texto: «{shown}»", lambda: self.searchEdit.clear()))
        if self.categoryCombo.currentData():
            chips.append(
                (
                    f"Categoría: {self.categoryCombo.currentText()}",
                    lambda: self.categoryCombo.setCurrentIndex(0),
                )
            )
        if self.priorityCombo.currentData():
            chips.append(
                (
                    f"Prioridad: {self.priorityCombo.currentText()}",
                    lambda: self.priorityCombo.setCurrentIndex(0),
                )
            )
        if self.statusCombo.currentData():
            chips.append(
                (
                    f"Estado: {self.statusCombo.currentText()}",
                    lambda: self.statusCombo.setCurrentIndex(0),
                )
            )
        mode = self.dateCombo.currentData()
        if mode and mode != self.DATE_ANY:
            if mode == self.DATE_CUSTOM:
                start, end = self._date_range()
                label = f"{start:%d/%m/%Y} – {end:%d/%m/%Y}"
            else:
                label = self.dateCombo.currentText()
            chips.append((f"Fecha: {label}", lambda: self.dateCombo.setCurrentIndex(0)))
        return chips

    def _update_chips(self) -> None:
        # Buidem els chips anteriors
        while self.chipsLayout.count():
            item = self.chipsLayout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(None)
                widget.deleteLater()

        chips = self._active_chips()
        self.chipsWidget.setVisible(bool(chips))
        if not chips:
            return

        caption = QLabel("Filtros activos:")
        caption.setObjectName("fieldLabel")
        self.chipsLayout.addWidget(caption)
        for text, remove in chips:
            chip = QPushButton(f"{text}   ✕")
            chip.setObjectName("filterChip")
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.setToolTip("Quitar este filtro")
            chip.clicked.connect(lambda _checked=False, action=remove: action())
            self.chipsLayout.addWidget(chip)
        self.chipsLayout.addStretch(1)
