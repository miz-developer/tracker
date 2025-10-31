# app/ui/goal_form.py
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit, QTextEdit,
    QPushButton, QHBoxLayout
)
from app.db import queries


class GoalForm(QDialog):
    def __init__(self, parent=None, goal=None):
        super().__init__(parent)
        self.setWindowTitle("Цель")
        self.goal = goal

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Название:"))
        self.title_input = QLineEdit()
        layout.addWidget(self.title_input)

        layout.addWidget(QLabel("Описание:"))
        self.desc_input = QTextEdit()
        layout.addWidget(self.desc_input)

        btns = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить")
        self.btn_cancel = QPushButton("Отмена")
        btns.addWidget(self.btn_save)
        btns.addWidget(self.btn_cancel)
        layout.addLayout(btns)

        if self.goal:
            self.title_input.setText(self.goal["title"])
            self.desc_input.setText(self.goal.get("description") or "")

        self.btn_save.clicked.connect(self.save_goal)
        self.btn_cancel.clicked.connect(self.reject)

    def save_goal(self):
        title = self.title_input.text().strip()
        desc = self.desc_input.toPlainText().strip()
        if not title:
            return
        if self.goal:
            queries.update_goal(self.goal["id"], title, desc)
        else:
            queries.create_goal(title, desc)
        self.accept()
