# app/ui/progress_form.py
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QTextEdit,
    QPushButton, QHBoxLayout, QDateEdit
)
from PySide6.QtCore import QDate
from app.db import queries


class ProgressForm(QDialog):
    def __init__(self, parent=None, goal=None, entry=None):
        super().__init__(parent)
        self.setWindowTitle("Запись прогресса")
        self.goal = goal
        self.entry = entry

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Дата:"))
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        layout.addWidget(self.date_input)

        layout.addWidget(QLabel("Что сделано:"))
        self.content_input = QTextEdit()
        layout.addWidget(self.content_input)

        btns = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить")
        self.btn_cancel = QPushButton("Отмена")
        btns.addWidget(self.btn_save)
        btns.addWidget(self.btn_cancel)
        layout.addLayout(btns)

        if self.entry:
            self.date_input.setDate(QDate.fromString(self.entry["entry_date"], "yyyy-MM-dd"))
            self.content_input.setText(self.entry["content"])

        self.btn_save.clicked.connect(self.save_entry)
        self.btn_cancel.clicked.connect(self.reject)

    def save_entry(self):
        entry_date = self.date_input.date().toString("yyyy-MM-dd")
        content = self.content_input.toPlainText().strip()
        if not content:
            return
        if self.entry:
            queries.update_progress(self.entry["id"], content, entry_date)
        else:
            queries.add_progress(self.goal["id"], entry_date, content)
        self.accept()
