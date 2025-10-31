# app/ui/progress_window.py
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHBoxLayout, QMessageBox, QFileDialog
)
import csv
import matplotlib.pyplot as plt
from collections import Counter

from app.db import queries
from app.ui.progress_form import ProgressForm


class ProgressWindow(QDialog):
    def __init__(self, parent=None, goal=None):
        super().__init__(parent)
        self.setWindowTitle(f"Прогресс по цели: {goal['title']}")
        self.resize(800, 500)
        self.goal = goal

        layout = QVBoxLayout(self)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["ID", "Дата", "Содержание"])
        layout.addWidget(self.table)

        btns = QHBoxLayout()
        self.btn_add = QPushButton("Добавить запись")
        self.btn_edit = QPushButton("Редактировать")
        self.btn_delete = QPushButton("Удалить")
        self.btn_export = QPushButton("Экспорт в CSV")
        self.btn_chart = QPushButton("Показать график")

        for b in (self.btn_add, self.btn_edit, self.btn_delete, self.btn_export, self.btn_chart):
            btns.addWidget(b)
        layout.addLayout(btns)

        self.btn_add.clicked.connect(self.add_entry)
        self.btn_edit.clicked.connect(self.edit_entry)
        self.btn_delete.clicked.connect(self.delete_entry)
        self.btn_export.clicked.connect(self.export_csv)
        self.btn_chart.clicked.connect(self.show_chart)

        self.load_entries()

    def load_entries(self):
        entries = queries.list_progress(self.goal["id"])
        self.table.setRowCount(len(entries))
        for row, e in enumerate(entries):
            self.table.setItem(row, 0, QTableWidgetItem(str(e["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(e["entry_date"]))
            self.table.setItem(row, 2, QTableWidgetItem(e["content"]))

    def add_entry(self):
        dlg = ProgressForm(self, self.goal)
        if dlg.exec():
            self.load_entries()

    def edit_entry(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите запись для редактирования")
            return
        entry_id = int(self.table.item(row, 0).text())
        entry = queries.get_progress(entry_id)
        dlg = ProgressForm(self, self.goal, entry)
        if dlg.exec():
            self.load_entries()

    def delete_entry(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Выберите запись для удаления")
            return
        entry_id = int(self.table.item(row, 0).text())
        confirm = QMessageBox.question(
            self, "Подтверждение", "Удалить выбранную запись?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            if queries.delete_progress(entry_id):
                QMessageBox.information(self, "Успех", "Запись удалена")
                self.load_entries()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось удалить запись")

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить как",
            f"progress_goal_{self.goal['id']}.csv",
            "CSV Files (*.csv)"
        )
        if not path:
            return

        entries = queries.list_progress(self.goal["id"])
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["ID", "Дата", "Содержание"])
                for e in entries:
                    w.writerow([e["id"], e["entry_date"], e["content"]])
            QMessageBox.information(self, "Успех", f"Прогресс сохранён в {path}")
        except Exception as ex:
            QMessageBox.warning(self, "Ошибка", f"Не удалось сохранить файл: {ex}")

    def show_chart(self):
        entries = queries.list_progress(self.goal["id"])
        if not entries:
            QMessageBox.information(self, "Нет данных", "Для этой цели ещё нет записей")
            return

        dates = [e["entry_date"] for e in entries]
        counts = Counter(dates)
        x = sorted(counts.keys())
        y = [counts[d] for d in x]

        plt.figure(figsize=(8, 4))
        plt.plot(x, y, marker="o", linestyle="-", color="blue")
        plt.title(f"Прогресс по цели: {self.goal['title']}")
        plt.xlabel("Дата")
        plt.ylabel("Количество записей")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()
