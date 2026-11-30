
# -*- coding: utf-8 -*-

################################################################################
## Interfaz mejorada del Gestor de Incidencias
## Basada en main_window.ui
################################################################################

from PySide6.QtCore import (
    QCoreApplication,
    QMetaObject,
    Qt,
)

from PySide6.QtGui import (
    QFont,
)

from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPlainTextEdit,
    QSizePolicy,
    QSplitter,
    QTableView,
    QVBoxLayout,
    QWidget,
    QAbstractItemView,
)


class Ui_MainWindow(object):

    def setupUi(self, MainWindow):

        if not MainWindow.objectName():
            MainWindow.setObjectName("MainWindow")

        # -------------------------------------------------
        # VENTANA PRINCIPAL
        # -------------------------------------------------

        MainWindow.resize(1150, 720)
        MainWindow.setMinimumSize(900, 550)

        MainWindow.setStyleSheet("""
            QMainWindow {
                background-color: #F1F5F9;
            }

            QWidget#centralwidget {
                background-color: #F1F5F9;
            }

            QLineEdit, QComboBox {
                background-color: white;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding: 9px 12px;
                color: #1E293B;
                font-size: 10pt;
                min-height: 22px;
            }

            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #2563EB;
            }

            QTableView {
                background-color: white;
                alternate-background-color: #F8FAFC;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
                gridline-color: #E2E8F0;
                color: #334155;
                font-size: 10pt;
                selection-background-color: #DBEAFE;
                selection-color: #1E40AF;
                outline: none;
            }

            QTableView::item {
                padding: 7px;
                border-bottom: 1px solid #E2E8F0;
            }

            QTableView::item:selected {
                background-color: #DBEAFE;
                color: #1E40AF;
            }

            QHeaderView::section {
                background-color: #1E293B;
                color: white;
                padding: 12px 7px;
                border: none;
                font-weight: bold;
                font-size: 10pt;
            }

            QPlainTextEdit {
                background-color: white;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
                padding: 12px;
                color: #334155;
                font-size: 10pt;
                selection-background-color: #BFDBFE;
            }

            QSplitter::handle {
                background-color: #E2E8F0;
                width: 5px;
            }

            QSplitter::handle:hover {
                background-color: #93C5FD;
            }
        """)

        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")

        self.verticalLayout = QVBoxLayout(self.centralwidget)
        self.verticalLayout.setContentsMargins(16, 16, 16, 16)
        self.verticalLayout.setSpacing(14)
        self.verticalLayout.setObjectName("verticalLayout")

        # -------------------------------------------------
        # BARRA DE FILTROS
        # -------------------------------------------------

        self.filterLayout = QHBoxLayout()
        self.filterLayout.setSpacing(10)
        self.filterLayout.setObjectName("filterLayout")

        self.searchEdit = QLineEdit(self.centralwidget)
        self.searchEdit.setObjectName("searchEdit")
        self.searchEdit.setMinimumWidth(250)
        self.searchEdit.setPlaceholderText(
            "Buscar por título, descripción o responsable..."
        )

        self.filterLayout.addWidget(self.searchEdit, 3)

        self.statusFilter = QComboBox(self.centralwidget)
        self.statusFilter.setObjectName("statusFilter")
        self.statusFilter.setMinimumWidth(160)

        self.filterLayout.addWidget(self.statusFilter, 1)

        self.priorityFilter = QComboBox(self.centralwidget)
        self.priorityFilter.setObjectName("priorityFilter")
        self.priorityFilter.setMinimumWidth(160)

        self.filterLayout.addWidget(self.priorityFilter, 1)

        self.verticalLayout.addLayout(self.filterLayout)

        # -------------------------------------------------
        # ÁREA PRINCIPAL: TABLA + DETALLES
        # -------------------------------------------------

        self.mainSplitter = QSplitter(self.centralwidget)
        self.mainSplitter.setObjectName("mainSplitter")
        self.mainSplitter.setOrientation(Qt.Orientation.Horizontal)
        self.mainSplitter.setChildrenCollapsible(False)

        # -------------------------------------------------
        # TABLA DE INCIDENCIAS
        # -------------------------------------------------

        self.incidentsTable = QTableView(self.mainSplitter)
        self.incidentsTable.setObjectName("incidentsTable")

        self.incidentsTable.setAlternatingRowColors(True)
        self.incidentsTable.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.incidentsTable.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.incidentsTable.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.incidentsTable.setShowGrid(True)
        self.incidentsTable.setSortingEnabled(True)

        self.incidentsTable.verticalHeader().setVisible(False)
        self.incidentsTable.verticalHeader().setDefaultSectionSize(42)

        header = self.incidentsTable.horizontalHeader()
        header.setHighlightSections(False)
        header.setStretchLastSection(True)

        # Ajuste de columnas
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        self.mainSplitter.addWidget(self.incidentsTable)

        # -------------------------------------------------
        # PANEL LATERAL DE DETALLES
        # -------------------------------------------------

        self.detailPanel = QPlainTextEdit(self.mainSplitter)
        self.detailPanel.setObjectName("detailPanel")

        self.detailPanel.setReadOnly(True)
        self.detailPanel.setPlaceholderText(
            "Selecciona una incidencia de la tabla para consultar "
            "su información y descripción completa."
        )

        self.detailPanel.setMinimumWidth(270)

        self.mainSplitter.addWidget(self.detailPanel)

        # Proporción inicial tabla / detalles
        self.mainSplitter.setSizes([760, 340])

        self.verticalLayout.addWidget(self.mainSplitter)

        # -------------------------------------------------
        # VENTANA
        # -------------------------------------------------

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)

    # -------------------------------------------------
    # TEXTOS
    # -------------------------------------------------

    def retranslateUi(self, MainWindow):

        MainWindow.setWindowTitle(
            QCoreApplication.translate(
                "MainWindow",
                "Gestor de incidencias",
                None
            )
        )

        self.searchEdit.setPlaceholderText(
            QCoreApplication.translate(
                "MainWindow",
                "Buscar incidencias...",
                None
            )
        )

        self.detailPanel.setPlaceholderText(
            QCoreApplication.translate(
                "MainWindow",
                "Selecciona una incidencia para ver sus detalles.",
                None
            )
        )
