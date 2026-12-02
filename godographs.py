"""Travel-time curves for a homogeneous layer over a dipping half-space."""

import argparse
import sys

import numpy as np
from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFormLayout, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPushButton, QSlider, QSpinBox, QVBoxLayout, QWidget,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from matplotlib.figure import Figure


UPPER_VELOCITY = 600
NORMAL_DEPTH = 15
DEMO_VELOCITY = 2200
DEMO_DIP = 18
PAPER = '#f7f3e9'
INK = '#21383a'
DIRECT = '#176b72'
REFRACTED = ('#a6312b', '#bb541d', '#927400')

TEXT = {
    'en': {
        'name': 'Godographs', 'subtitle': 'Seismic travel times · dipping interface',
        'velocity': 'Lower-layer velocity (m/s)', 'dip': 'Interface dip (°)',
        'color': 'Refracted curve color', 'colors': ('Red', 'Orange', 'Gold'),
        'reset': 'Reset example', 'help': 'Guide',
        'constants': 'Upper layer 600 m/s   ·   Normal depth 15 m',
        'distance': 'Offset (m)', 'time': 'Travel time (ms)',
        'direct': 'Direct arrival', 'refracted': 'Refracted arrival',
        'tip': 'Adjust the lower-layer velocity and interface dip to redraw the curves. Use the toolbar to zoom, pan, or save the plot.',
        'tools': {'Home': 'Home', 'Back': 'Back', 'Forward': 'Forward', 'Pan': 'Pan', 'Zoom': 'Zoom',
                  'Subplots': 'Subplots', 'Customize': 'Customize', 'Save': 'Save'},
    },
    'ru': {
        'name': 'Годографы', 'subtitle': 'Время пробега · наклонная граница',
        'velocity': 'Скорость нижнего слоя (м/с)', 'dip': 'Угол наклона границы (°)',
        'color': 'Цвет преломлённой волны', 'colors': ('Красный', 'Оранжевый', 'Золотистый'),
        'reset': 'Сбросить пример', 'help': 'Инструкция',
        'constants': 'Верхний слой 600 м/с   ·   Глубина по нормали 15 м',
        'distance': 'Расстояние (м)', 'time': 'Время пробега (мс)',
        'direct': 'Прямая волна', 'refracted': 'Преломлённая волна',
        'tip': 'Меняйте скорость нижнего слоя и угол границы, чтобы перестроить кривые. Панель под графиком позволяет менять масштаб, перемещать область просмотра и сохранять рисунок.',
        'tools': {'Home': 'Исходный вид', 'Back': 'Назад', 'Forward': 'Вперёд', 'Pan': 'Перемещение',
                  'Zoom': 'Масштаб', 'Subplots': 'Разметка', 'Customize': 'Настройки', 'Save': 'Сохранить'},
    },
}


def travel_times(offsets, velocity, dip):
    """Return direct times, refracted offsets, and refracted times (m, ms)."""
    if not 1000 <= velocity <= 3000 or not 0 <= dip <= 20:
        raise ValueError('Velocity must be 1000–3000 m/s and dip must be 0–20°.')
    critical = np.arcsin(UPPER_VELOCITY / velocity)
    angle = np.deg2rad(dip)
    sine, cosine = np.sin(critical), np.cos(critical)
    sin_dip, cos_dip = np.sin(angle), np.cos(angle)
    shift = (
        NORMAL_DEPTH * sine / (cosine * cos_dip)
        + NORMAL_DEPTH * sine * (1 + sine * sin_dip / (cosine * cos_dip))
        / np.cos(critical + angle)
    )
    intercept = 2 * NORMAL_DEPTH * cosine / UPPER_VELOCITY
    slope = np.sin(critical + angle) / UPPER_VELOCITY
    offsets = np.asarray(offsets)
    return offsets / UPPER_VELOCITY * 1000, offsets + shift, (intercept + slope * offsets) * 1000


class Godographs(QMainWindow):
    def __init__(self, language='en'):
        super().__init__()
        self.language = language
        self.resize(960, 700)
        self.setMinimumSize(760, 610)
        self.setStyleSheet('QMainWindow, QWidget#workspace { background: #f7f3e9; color: #21383a; } '
                           'QLabel#title { font-size: 25px; font-weight: bold; color: #21383a; } '
                           'QLabel#constants { color: #51605e; }')
        workspace = QWidget(objectName='workspace')
        self.setCentralWidget(workspace)
        layout = QVBoxLayout(workspace)
        layout.setContentsMargins(16, 11, 16, 12)

        header = QHBoxLayout()
        self.title = QLabel(objectName='title')
        header.addWidget(self.title)
        header.addStretch()
        self.languages = QComboBox()
        for key, name in [('en', 'English'), ('ru', 'Русский')]:
            self.languages.addItem(name, key)
        self.languages.setCurrentIndex(self.languages.findData(language))
        header.addWidget(self.languages)
        layout.addLayout(header)

        self.figure = Figure(facecolor=PAPER, layout='constrained')
        self.axes = self.figure.add_subplot()
        self.axes.set_facecolor('#fdfaf2')
        self.axes.set(xlim=(0, 200), ylim=(0, 350))
        self.axes.spines[['top', 'right']].set_visible(False)
        self.axes.grid(True, color='#c6c9bb', alpha=.72, linewidth=.8)
        self.axes.set_axisbelow(True)
        self.axes.tick_params(colors=INK)
        self.direct, = self.axes.plot([], [], color=DIRECT, linewidth=2.4)
        self.refracted, = self.axes.plot([], [], color=REFRACTED[0], linewidth=2.4)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.toolbar = NavigationToolbar2QT(self.canvas, self)
        layout.addWidget(self.canvas, 1)
        layout.addWidget(self.toolbar)
        self.tool_names = {action: (action.text(), action.toolTip()) for action in self.toolbar.actions() if action.text()}

        fields = QFormLayout()
        self.velocity_label = QLabel()
        self.dip_label = QLabel()
        self.color_label = QLabel()
        velocity_row, self.velocity = self.parameter(1000, 3000, 200, DEMO_VELOCITY)
        dip_row, self.dip = self.parameter(0, 20, 2, DEMO_DIP)
        fields.addRow(self.velocity_label, velocity_row)
        fields.addRow(self.dip_label, dip_row)
        self.palette = QComboBox()
        fields.addRow(self.color_label, self.palette)
        layout.addLayout(fields)

        footer = QHBoxLayout()
        self.constants = QLabel(objectName='constants')
        footer.addWidget(self.constants)
        footer.addStretch()
        self.help_button = QPushButton()
        self.reset_button = QPushButton()
        footer.addWidget(self.help_button)
        footer.addWidget(self.reset_button)
        layout.addLayout(footer)

        self.velocity.valueChanged.connect(self.redraw)
        self.dip.valueChanged.connect(self.redraw)
        self.palette.currentIndexChanged.connect(self.redraw)
        self.languages.currentIndexChanged.connect(self.translate)
        self.help_button.clicked.connect(self.show_help)
        self.reset_button.clicked.connect(self.reset)
        self.translate()
        self.toolbar.push_current()

    @staticmethod
    def parameter(low, high, step, initial):
        spin = QSpinBox()
        spin.setRange(low, high)
        spin.setSingleStep(step)
        spin.setValue(initial)
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, (high - low) // step)
        slider.setValue((initial - low) // step)

        def track(value):
            with QSignalBlocker(slider):
                slider.setValue(round((value - low) / step))

        slider.valueChanged.connect(lambda position: spin.setValue(low + position * step))
        spin.valueChanged.connect(track)
        row = QHBoxLayout()
        row.addWidget(slider, 1)
        row.addWidget(spin)
        return row, spin

    def translate(self):
        self.language = self.languages.currentData()
        text = TEXT[self.language]
        self.setWindowTitle(text['name'])
        self.title.setText(text['name'])
        self.velocity_label.setText(text['velocity'])
        self.dip_label.setText(text['dip'])
        self.color_label.setText(text['color'])
        self.constants.setText(text['constants'])
        self.reset_button.setText(text['reset'])
        self.help_button.setText(text['help'])
        self.axes.set_title(text['subtitle'], loc='left', color=INK)
        self.axes.set_xlabel(text['distance'], color=INK)
        self.axes.set_ylabel(text['time'], color=INK)
        self.direct.set_label(text['direct'])
        self.refracted.set_label(text['refracted'])
        for action, (name, tooltip) in self.tool_names.items():
            translated = text['tools'].get(name, name)
            action.setText(translated)
            action.setToolTip(translated if self.language == 'ru' else tooltip)
        selected = max(0, self.palette.currentIndex())
        with QSignalBlocker(self.palette):
            self.palette.clear()
            self.palette.addItems(text['colors'])
            self.palette.setCurrentIndex(selected)
        self.redraw()

    def redraw(self):
        offsets = np.arange(0, 200, 10)
        direct, refraction_offsets, refracted = travel_times(offsets, self.velocity.value(), self.dip.value())
        self.direct.set_data(offsets, direct)
        self.refracted.set_data(refraction_offsets, refracted)
        self.refracted.set_color(REFRACTED[self.palette.currentIndex()])
        self.axes.legend(loc='upper left', facecolor='#fdfaf2', framealpha=1, edgecolor='#c6c9bb')
        self.canvas.draw_idle()

    def reset(self):
        self.velocity.setValue(DEMO_VELOCITY)
        self.dip.setValue(DEMO_DIP)
        self.palette.setCurrentIndex(0)
        self.toolbar.home()

    def show_help(self):
        text = TEXT[self.language]
        QMessageBox.information(self, text['help'], text['tip'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('en', 'ru'), default='en')
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    window = Godographs(args.lang)
    window.show()
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
