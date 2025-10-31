# app/ui/main_window.py
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QHBoxLayout, QMessageBox
)
from app.ui.goal_form import GoalForm
from app.ui.progress_window import ProgressWindow
from app.ui.archive_window import ArchiveWindow
from app.db import queries


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Трекер целей")
        self.resize(900, 600)

        # Центральный виджет
        central = QWidget()
        layout = QVBoxLayout(central)
        self.setCentralWidget(central)

        # Таблица целей
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Название", "Статус"])
        layout.addWidget(self.table)

        # Кнопки
        btns = QHBoxLayout()
        self.btn_add = QPushButton("Добавить цель")
        self.btn_edit = QPushButton("Редактировать")
        self.btn_archive = QPushButton("Завершить")
        self.btn_delete = QPushButton("Удалить")
        self.btn_progress = QPushButton("Прогресс")
        self.btn_archive_view = QPushButton("Архив")

        for b in (self.btn_add, self.btn_edit, self.btn_archive,
                  self.btn_delete, self.btn_progress, self.btn_archive_view):
            btns.addWidget(b)
        layout.addLayout(btns)

        # Сигналы
        self.btn_add.clicked.connect(self.add_goal)
        self.btn_edit.clicked.connect(self.edit_goal)
        self.btn_archive.clicked.connect(self.archive_goal)
        self.btn_delete.clicked.connect(self.delete_goal)
        self.btn_progress.clicked.connect(self.open_progress)
        self.btn_archive_view.clicked.connect(self.open_archive)

        # Загрузка целей
        self.load_goals()

    def load_goals(self):
        goals = queries.list_goals()
        self.table.setRowCount(len(goals))
        for row, g in enumerate(goals):
            self.table.setItem(row, 0, QTableWidgetItem(str(g["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(g["title"]))
            self.table.setItem(row, 2, QTableWidgetItem(g["status"]))

    def _selected_goal_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        return int(self.table.item(row, 0).text())

    def add_goal(self):
        dlg = GoalForm(self)
        if dlg.exec():
            self.load_goals()

    def edit_goal(self):
        gid = self._selected_goal_id()
        if gid is None:
            QMessageBox.warning(self, "Ошибка", "Выберите цель для редактирования")
            return
        goal = queries.get_goal(gid)
        dlg = GoalForm(self, goal)
        if dlg.exec():
            self.load_goals()

    def archive_goal(self):
        gid = self._selected_goal_id()
        if gid is None:
            QMessageBox.warning(self, "Ошибка", "Выберите цель для завершения")
            return
        if queries.archive_goal(gid):
            QMessageBox.information(self, "Успех", "Цель перенесена в архив")
            self.load_goals()
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось завершить цель")

    def delete_goal(self):
        gid = self._selected_goal_id()
        if gid is None:
            QMessageBox.warning(self, "Ошибка", "Выберите цель для удаления")
            return
        confirm = QMessageBox.question(
            self, "Подтверждение", "Удалить выбранную цель?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            if queries.delete_goal(gid):
                QMessageBox.information(self, "Успех", "Цель удалена")
                self.load_goals()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось удалить цель")

    def open_progress(self):
        gid = self._selected_goal_id()
        if gid is None:
            QMessageBox.warning(self, "Ошибка", "Выберите цель для просмотра прогресса")
            return
        goal = queries.get_goal(gid)
        ProgressWindow(self, goal).exec()

    def open_archive(self):
        ArchiveWindow(self).exec()
