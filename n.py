import csv
import random
import sys
from pathlib import Path

from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QGroupBox,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
)


BASE_DIR = Path(__file__).resolve().parent
WORD_FILE = BASE_DIR / "n.csv"
IMAGE_DIR = BASE_DIR / "Hirsipuu"
MAX_WRONG_GUESSES = 5


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Hirsipuu")
        self._word = self.hae_sana()
        self._correct_guesses = []
        self._wrong_guesses = []
        self._wrong_guess_count = 0

        fontti = self.font()
        fontti.setPointSize(20)

        self._container = QGroupBox()
        self._layout = QVBoxLayout(self._container)

        self._word_label = QLabel("Arvattava sana:")
        self._word_label.setFont(fontti)
        self._word_display = QLabel(self.muodosta_sana(""))
        self._word_display.setFont(fontti)
        self._guesses_label = QLabel("Yritetyt kirjaimet:")
        self._guesses_label.setFont(fontti)
        self._instruction_label = QLabel("Anna kirjain tai arvaa sana:")
        self._instruction_label.setFont(fontti)
        self._input = QLineEdit()
        self._input.setFixedHeight(30)
        self._submit_button = QPushButton("Hyvaksy kirjain tai sana")
        self._submit_button.clicked.connect(self.painettu)
        self._new_game_button = QPushButton("Uusi peli")
        self._new_game_button.clicked.connect(self.alusta)
        self._image_label = QLabel()
        self._image_label.setScaledContents(True)
        self._image_label.setFixedHeight(200)

        self._layout.addWidget(self._word_label)
        self._layout.addWidget(self._word_display)
        self._layout.addWidget(self._guesses_label)
        self._layout.addWidget(self._instruction_label)
        self._layout.addWidget(self._input)
        self._layout.addWidget(self._submit_button)
        self._layout.addWidget(self._new_game_button)
        self._layout.addWidget(self._image_label)

        self.setCentralWidget(self._container)
        self._paivita_kuva()

    def hae_sana(self):
        with WORD_FILE.open("r", encoding="utf-8", newline="") as csvfile:
            reader = csv.DictReader(csvfile, delimiter="\t")
            words = [
                row["Hakusana"].strip()
                for row in reader
                if row.get("Hakusana") and "-" not in row["Hakusana"]
            ]

        if not words:
            raise RuntimeError("Sanalistasta ei loytynyt kelvollisia sanoja")
        return random.choice(words).lower()

    def alusta(self):
        self._word = self.hae_sana()
        self._correct_guesses = []
        self._wrong_guesses = []
        self._wrong_guess_count = 0
        self._word_display.setText(self.muodosta_sana(""))
        self._guesses_label.setText("Yritetyt kirjaimet:")
        self._input.clear()
        self._input.setEnabled(True)
        self._submit_button.setEnabled(True)
        self._paivita_kuva()
        self._input.setFocus()

    def muodosta_sana(self, guess):
        guess = guess.lower()
        if len(guess) == 1 and guess in self._word:
            self._correct_guesses.append(guess)

        characters = []
        for character in self._word:
            if character in self._correct_guesses:
                characters.append(character + " ")
            else:
                characters.append("_ ")

        display = "".join(characters).strip()
        if "_" not in display:
            self._lopeta_peli(True)
        return display

    def _paivita_kuva(self):
        image_number = min(self._wrong_guess_count + 1, 6)
        image_path = IMAGE_DIR / f"h{image_number}.png"
        pixmap = QPixmap(str(image_path))
        self._image_label.setPixmap(pixmap)

    def _lopeta_peli(self, won):
        self._input.setEnabled(False)
        self._submit_button.setEnabled(False)
        if won:
            self._word_display.setText("Loysit oikean sanan!\nSana oli " + self._word)
        else:
            self._word_display.setText("Havisit! Sana oli\n" + self._word)

    def painettu(self):
        guess = self._input.text().strip().lower()
        if not guess:
            return

        if len(guess) == 1:
            if guess in self._word:
                if guess not in self._correct_guesses:
                    self._correct_guesses.append(guess)
            elif guess not in self._wrong_guesses:
                self._wrong_guesses.append(guess)
                self._wrong_guess_count += 1
        elif guess == self._word:
            self._lopeta_peli(True)
        else:
            self._wrong_guesses.append(guess)
            self._wrong_guess_count += 1

        if self._wrong_guess_count >= MAX_WRONG_GUESSES:
            self._lopeta_peli(False)
        else:
            self._word_display.setText(self.muodosta_sana(guess))

        correct = "".join(self._correct_guesses)
        wrong = "".join(self._wrong_guesses)
        self._guesses_label.setText(
            "Yritetyt kirjaimet: "
            '<font color="green">' + correct + "</font>"
            '<font color="red">' + wrong + "</font>"
        )
        self._input.clear()
        self._input.setFocus()
        self._paivita_kuva()


def main():
    app = QApplication.instance() or QApplication(sys.argv)
    main_win = MainWindow()
    main_win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
