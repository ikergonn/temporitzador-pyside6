
from __future__ import annotations

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtGui import QColor, QBrush, QFont

from .models import Incident, Priority, Status


class IncidentTableModel(QAbstractTableModel):

    HEADERS = [
        "ID",
        "Título",
        "Categoría",
        "Prioridad",
        "Estado",
        "Responsable",
        "Vencimiento",
    ]

    PRIORITY_COLORS = {
        Priority.CRITICAL: ("#FEE2E2", "#991B1B"),
        Priority.HIGH: ("#FFEDD5", "#9A3412"),
        Priority.MEDIUM: ("#FEF3C7", "#92400E"),
        Priority.LOW: ("#DCFCE7", "#166534"),
    }

    STATUS_COLORS = {
        Status.OPEN: ("#DBEAFE", "#1E40AF"),
        Status.IN_PROGRESS: ("#EDE9FE", "#5B21B6"),
        Status.BLOCKED: ("#FEE2E2", "#991B1B"),
        Status.CLOSED: ("#DCFCE7", "#166534"),
    }

    def __init__(self, incidents: list[Incident] | None = None):
        super().__init__()
        self._incidents = list(incidents or [])

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self._incidents)

    def columnCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.HEADERS)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None

        if not 0 <= index.row() < len(self._incidents):
            return None

        if not 0 <= index.column() < len(self.HEADERS):
            return None

        incident = self._incidents[index.row()]
        column = index.column()

        values = [
            incident.id,
            incident.title,
            incident.category,
            incident.priority.value.replace("_", " ").capitalize(),
            incident.status.value.replace("_", " ").capitalize(),
            incident.assignee,
            incident.due_date,
        ]

        # Texto de las celdas
        if role == Qt.ItemDataRole.DisplayRole:
            value = values[column]
            return "" if value is None else str(value)

        # Descripción completa al pasar el ratón
        if role == Qt.ItemDataRole.ToolTipRole:
            return (
                f"Incidencia: {incident.id}\n"
                f"Título: {incident.title}\n\n"
                f"Descripción:\n"
                f"{incident.description or 'Sin descripción'}"
            )

        # Colores de prioridad y estado
        if role == Qt.ItemDataRole.BackgroundRole:

            if column == 3:
                colors = self.PRIORITY_COLORS.get(incident.priority)
                if colors:
                    return QBrush(QColor(colors[0]))

            if column == 4:
                colors = self.STATUS_COLORS.get(incident.status)
                if colors:
                    return QBrush(QColor(colors[0]))

            return QBrush(
                QColor("#FFFFFF" if index.row() % 2 == 0 else "#F8FAFC")
            )

        # Color del texto
        if role == Qt.ItemDataRole.ForegroundRole:

            if column == 3:
                colors = self.PRIORITY_COLORS.get(incident.priority)
                if colors:
                    return QBrush(QColor(colors[1]))

            if column == 4:
                colors = self.STATUS_COLORS.get(incident.status)
                if colors:
                    return QBrush(QColor(colors[1]))

            return QBrush(QColor("#334155"))

        # Negrita en columnas importantes
        if role == Qt.ItemDataRole.FontRole:
            if column in (0, 3, 4):
                font = QFont()
                font.setBold(True)
                return font

        # Alineación
        if role == Qt.ItemDataRole.TextAlignmentRole:
            if column in (0, 3, 4, 6):
                return Qt.AlignmentFlag.AlignCenter

        return None

    def headerData(
        self,
        section,
        orientation,
        role=Qt.ItemDataRole.DisplayRole
    ):
        if role != Qt.ItemDataRole.DisplayRole:
            return None

        if orientation == Qt.Orientation.Horizontal:
            if 0 <= section < len(self.HEADERS):
                return self.HEADERS[section]

        return section + 1

    def update_incidents(self, incidents: list[Incident]):
        self.beginResetModel()
        self._incidents = list(incidents)
        self.endResetModel()

    def incident_at(self, row: int) -> Incident | None:
        if 0 <= row < len(self._incidents):
            return self._incidents[row]

        return None
