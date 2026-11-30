
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from ..models import Incident, IncidentFilters, Status
from ..services import IncidentService, IncidentValidationError
from ..qt_models import IncidentTableModel
from .components.search_panel import AdvancedSearchPanel
from .dialogs import IncidentDialog
from .ui_prova import Ui_MainWindow


class MainWindow(QMainWindow):
    """Ventana principal del Gestor de Incidencias."""

    def __init__(self, service: IncidentService) -> None:
        super().__init__()

        self.service = service

        # Configurar interfaz
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.setWindowTitle("Gestor de Incidencias")
        self.resize(1200, 750)
        self.setMinimumSize(950, 600)

        # Modelo de incidencias
        self.model = IncidentTableModel()
        self.ui.tableView.setModel(self.model)

        # Configuración de la tabla
        self.ui.tableView.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.ui.tableView.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.ui.tableView.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.ui.tableView.setAlternatingRowColors(True)
        self.ui.tableView.setWordWrap(False)
        self.ui.tableView.verticalHeader().setVisible(False)
        self.ui.tableView.verticalHeader().setDefaultSectionSize(42)

        header = self.ui.tableView.horizontalHeader()
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        header.setStretchLastSection(True)

        # -------------------------------------------------
        # PANEL LATERAL DE DETALLES
        # -------------------------------------------------

        self.detailPanel = QPlainTextEdit()
        self.detailPanel.setObjectName("detailPanel")
        self.detailPanel.setReadOnly(True)

        self.detailPanel.setPlaceholderText(
            "Selecciona una incidencia de la tabla "
            "para consultar toda su información."
        )

        self.detailPanel.setMinimumWidth(280)

        # Separador entre tabla y detalles
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)

        # Reutilizar la tabla existente de Prova
        self.ui.horizontalLayout_2.removeWidget(
            self.ui.tableView
        )

        self.ui.tableView.setParent(None)

        self.splitter.addWidget(self.ui.tableView)
        self.splitter.addWidget(self.detailPanel)

        self.splitter.setStretchFactor(0, 3)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([800, 350])

        self.ui.horizontalLayout_2.addWidget(self.splitter)

        # Hacer que la ventana aproveche todo el espacio
        central_layout = QVBoxLayout(self.ui.centralwidget)
        central_layout.setContentsMargins(8, 8, 8, 8)
        central_layout.setSpacing(10)

        self.ui.horizontalLayoutWidget.setMinimumHeight(42)

        central_layout.addWidget(
            self.ui.horizontalLayoutWidget,
            0
        )

        # -------------------------------------------------
        # BÚSQUEDA AVANZADA (encima de la tabla)
        # -------------------------------------------------

        self.searchPanel = AdvancedSearchPanel()
        central_layout.addWidget(self.searchPanel, 0)

        central_layout.addWidget(
            self.ui.horizontalLayoutWidget_2,
            1
        )

        self._build_empty_state()

        # Cada cambio en el panel recalcula la tabla con los datos reales
        self.searchPanel.filtersChanged.connect(self.apply_filters)

        # Ctrl+F lleva el cursor al buscador
        self._find_shortcut = QShortcut(QKeySequence("Ctrl+F"), self)
        self._find_shortcut.activated.connect(self.searchPanel.focus_search)

        # -------------------------------------------------
        # BOTONES
        # -------------------------------------------------

        self.ui.pushButton_3.setText("Nueva incidencia")
        self.ui.pushButton_2.setText("Editar incidencia")
        self.ui.pushButton.setText("Eliminar incidencia")

        self.ui.pushButton_3.setObjectName("btnNueva")
        self.ui.pushButton_2.setObjectName("btnEditar")
        self.ui.pushButton.setObjectName("btnEliminar")

        self.ui.pushButton_3.clicked.connect(
            self.create_incident
        )

        self.ui.pushButton_2.clicked.connect(
            self.edit_selected
        )

        self.ui.pushButton.clicked.connect(
            self.delete_selected
        )

        # -------------------------------------------------
        # SELECCIÓN Y DETALLES
        # -------------------------------------------------

        self.ui.tableView.selectionModel().selectionChanged.connect(
            self.show_incident_details
        )

        # -------------------------------------------------
        # MENÚ
        # -------------------------------------------------

        self.ui.actionAbrir.triggered.connect(
            self.refresh
        )

        self.ui.actionCerrar.triggered.connect(
            self.close
        )

        # -------------------------------------------------
        # ESTILOS
        # -------------------------------------------------

        style_path = Path(__file__).with_name("prova.qss")

        if style_path.exists():
            self.setStyleSheet(
                style_path.read_text(encoding="utf-8")
            )

        # Estilo adicional del panel
        self.detailPanel.setStyleSheet("""
            QPlainTextEdit#detailPanel {
                background-color: #FFFFFF;
                color: #334155;
                border: 1px solid #DCE3EC;
                border-radius: 9px;
                padding: 14px;
                font-size: 10pt;
                selection-background-color: #BFDBFE;
            }
        """)

        # Cargar datos
        self.refresh()

    # -------------------------------------------------
    # ACTUALIZAR TABLA
    # -------------------------------------------------

    def refresh(self) -> None:
        """Recarga los datos conservando los filtros activos."""
        # Las categorías son texto libre: se leen de los datos reales
        # (así aparece enseguida una categoría recién creada).
        self.searchPanel.set_categories(self.service.list_categories())
        self.apply_filters()

    def apply_filters(self, filters: IncidentFilters | None = None) -> None:
        """Aplica los criterios del buscador sobre las incidencias reales."""
        if filters is None:
            filters = self.searchPanel.filters()

        incidents = self.service.list_incidents(filters)
        total = len(self.service.list_incidents())

        self.model.update_incidents(incidents)
        self.detailPanel.clear()

        shown = len(incidents)
        self.searchPanel.set_result_count(shown, total)

        # Mensaje "sin resultados" solo cuando los filtros lo provocan
        self.emptyState.setVisible(shown == 0 and filters.is_active())

        if filters.is_active():
            self.ui.statusbar.showMessage(
                f"{shown} de {total} incidencias coinciden con la búsqueda"
            )
        else:
            self.ui.statusbar.showMessage(
                f"{shown} incidencias registradas"
            )

    def _build_empty_state(self) -> None:
        """Mensaje centrado sobre la tabla cuando no hay resultados."""
        viewport = self.ui.tableView.viewport()

        self.emptyState = QWidget(viewport)
        self.emptyState.setObjectName("emptyState")

        layout = QVBoxLayout(self.emptyState)
        layout.setContentsMargins(24, 16, 24, 16)
        layout.setSpacing(6)

        title = QLabel("No se han encontrado incidencias")
        title.setObjectName("emptyTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        hint = QLabel("Prueba a cambiar los criterios o limpia los filtros.")
        hint.setObjectName("emptyHint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)

        button = QPushButton("Limpiar filtros")
        button.setObjectName("btnLimpiar")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.clicked.connect(self.searchPanel.clear_filters)

        layout.addWidget(title)
        layout.addWidget(hint)
        layout.addWidget(button, 0, Qt.AlignmentFlag.AlignCenter)

        # La tabla puede ser de cualquier tamaño: centramos el aviso dentro
        # de su viewport con un layout propio.
        holder = QVBoxLayout(viewport)
        holder.setContentsMargins(0, 0, 0, 0)
        holder.addWidget(self.emptyState, 0, Qt.AlignmentFlag.AlignCenter)

        self.emptyState.hide()

    # -------------------------------------------------
    # OBTENER INCIDENCIA SELECCIONADA
    # -------------------------------------------------

    def selected_incident(self) -> Incident | None:
        index = self.ui.tableView.currentIndex()

        if not index.isValid():
            return None

        return self.model.incident_at(index.row())

    # -------------------------------------------------
    # MOSTRAR DETALLES
    # -------------------------------------------------

    def show_incident_details(
        self,
        selected=None,
        deselected=None
    ) -> None:

        incident = self.selected_incident()

        if incident is None:
            self.detailPanel.clear()
            return

        priority = incident.priority.value.replace(
            "_", " "
        ).capitalize()

        status = incident.status.value.replace(
            "_", " "
        ).capitalize()

        tags = (
            ", ".join(incident.tags)
            if incident.tags
            else "Ninguna"
        )

        details = (
            f"DETALLES DE LA INCIDENCIA\n"
            f"{'━' * 35}\n\n"

            f"IDENTIFICADOR\n"
            f"{incident.id}\n\n"

            f"TÍTULO\n"
            f"{incident.title}\n\n"

            f"DESCRIPCIÓN\n"
            f"{'─' * 35}\n"
            f"{incident.description or 'Sin descripción'}\n\n"

            f"CATEGORÍA\n"
            f"{incident.category}\n\n"

            f"PRIORIDAD\n"
            f"{priority}\n\n"

            f"ESTADO\n"
            f"{status}\n\n"

            f"RESPONSABLE\n"
            f"{incident.assignee or 'Sin asignar'}\n\n"

            f"FECHA DE VENCIMIENTO\n"
            f"{incident.due_date or 'Sin fecha'}\n\n"

            f"ETIQUETAS\n"
            f"{tags}\n\n"

            f"FECHA DE CREACIÓN\n"
            f"{incident.created_at}\n\n"

            f"ÚLTIMA ACTUALIZACIÓN\n"
            f"{incident.updated_at}"
        )

        self.detailPanel.setPlainText(details)

    # -------------------------------------------------
    # CREAR INCIDENCIA
    # -------------------------------------------------

    def create_incident(self) -> None:
        dialog = IncidentDialog(self)

        if dialog.exec() != IncidentDialog.Accepted:
            return

        try:
            payload = dialog.payload()

            incident = self.service.create_incident(
                title=str(payload["title"]),
                description=str(payload["description"]),
                category=str(payload["category"]),
                priority=payload["priority"],
                assignee=str(payload["assignee"]),
                due_date=str(payload["due_date"]),
                tags=list(payload["tags"]),
            )

            if payload["status"] != Status.OPEN:
                self.service.change_status(
                    incident.id,
                    payload["status"]
                )

        except (IncidentValidationError, ValueError) as exc:
            QMessageBox.warning(
                self,
                "Error de validación",
                str(exc)
            )
            return

        self.refresh()

        QMessageBox.information(
            self,
            "Incidencia creada",
            "La incidencia se ha creado correctamente."
        )

    # -------------------------------------------------
    # EDITAR INCIDENCIA
    # -------------------------------------------------

    def edit_selected(self) -> None:
        incident = self.selected_incident()

        if incident is None:
            QMessageBox.information(
                self,
                "Editar incidencia",
                "Selecciona una incidencia para editarla."
            )
            return

        dialog = IncidentDialog(self, incident)

        if dialog.exec() != IncidentDialog.Accepted:
            return

        try:
            self.service.update_incident(
                incident.id,
                **dialog.payload()
            )

        except (IncidentValidationError, ValueError) as exc:
            QMessageBox.warning(
                self,
                "Error de validación",
                str(exc)
            )
            return

        self.refresh()

        QMessageBox.information(
            self,
            "Incidencia actualizada",
            "Los cambios se han guardado correctamente."
        )

    # -------------------------------------------------
    # ELIMINAR INCIDENCIA
    # -------------------------------------------------

    def delete_selected(self) -> None:
        incident = self.selected_incident()

        if incident is None:
            QMessageBox.information(
                self,
                "Eliminar incidencia",
                "Selecciona una incidencia para eliminarla."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirmar eliminación",
            (
                f"¿Seguro que quieres eliminar "
                f"la incidencia {incident.id}?"
            ),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        self.service.delete_incident(incident.id)

        self.refresh()

        QMessageBox.information(
            self,
            "Incidencia eliminada",
            "La incidencia se ha eliminado correctamente."
        )
