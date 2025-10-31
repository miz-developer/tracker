# app/ui/archive_window.py
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QMessageBox
)
from app.db import queries
from app.ui.progress_window import ProgressWindow


class ArchiveWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Архив целей")
        self.resize(800, 500)

        layout = QVBoxLayout(self)

        # Таблица архивных целей
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Название", "Дата архивации"])
        layout.addWidget(self.table)

        # Кнопки
        btns = QHBoxLayout()
        self.btn_view = QPushButton("Прогресс")
        self.btn_delete = QPushButton("Удалить навсегда")
        btns.addWidget(self.btn_view)
        btns.addWidget(self.btn_delete)
        layout.addLayout(btns)

        # Сигналы
        self.btn_view.clicked.connect(self.view_progress)
        self.btn_delete.clicked.connect(self.delete_goal)

        # Загрузка целей
        self.load_archive()

    def load_archive(self):
        goals = queries.list_goals(status="archived")
        self.table.setRowCount(len(goals))
        for row, g in enumerate(goals):
            self.table.setItem(row, 0, QTableWidgetItem(str(g["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(g["title"]))
            self.table.setItem(row, 2, QTableWidgetItem(g.get("archived_at") or ""))

    def _selected_goal_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        return int(self.table.item(row, 0).text())

    def view_progress(self):
        gid = self._selected_goal_id()
        if gid is None:
            QMessageBox.warning(self, "Ошибка", "Выберите цель")
            return
        goal = queries.get_goal(gid)
        ProgressWindow(self, goal).exec()

    def delete_goal(self):
        gid = self._selected_goal_id()
        if gid is None:
            QMessageBox.warning(self, "Ошибка", "Выберите цель для удаления")
            return
        confirm = QMessageBox.question(
            self, "Подтверждение",
            "Удалить цель навсегда? (Все записи прогресса тоже будут удалены)",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            if queries.delete_goal(gid):
                QMessageBox.information(self, "Успех", "Цель удалена")
                self.load_archive()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось удалить цель")
