import sys
import os
import json
import vlc
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QFileDialog,
    QLabel, QHBoxLayout, QFrame, QSlider
)
from PyQt5.QtCore import QTimer, Qt, QPoint
from PyQt5.QtGui import QPainter, QColor, QPolygon, QKeySequence, QFont
from PyQt5.QtWidgets import QShortcut

os.add_dll_directory(r"C:\Program Files\VideoLAN\VLC")  # 改成你自己的 VLC 安装目录

CONFIG_FILE = "config.json"  # 配置文件保存路径


class MarkedSlider(QSlider):
    """带标记点的进度条"""
    def __init__(self, orientation, parent=None):
        super().__init__(orientation, parent)
        self.mark_pos = None

    def setMark(self, pos):
        self.mark_pos = pos
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.mark_pos is not None:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setBrush(QColor(255, 80, 80))  # 红色标记
            x = int(self.mark_pos * (self.width() - 10)) + 5
            y = self.height() // 2
            triangle = QPolygon([
                QPoint(x, y - 6),
                QPoint(x - 4, y - 12),
                QPoint(x + 4, y - 12)
            ])
            painter.drawPolygon(triangle)


class Player(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("现代风格播放器")
        self.resize(900, 600)

        # VLC
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()

        # 上次目录
        self.last_dir = self.load_last_dir()

        # 视频显示区域
        self.videoFrame = QFrame(self)
        self.videoFrame.setStyleSheet("background-color: black; border: 1px solid #444;")
        self.videoFrame.setFixedHeight(450)

        # 控件按钮
        self.openBtn = QPushButton("📂")
        self.openBtn.setToolTip("打开文件 (快捷键: 无)")
        self.playBtn = QPushButton("▶")
        self.playBtn.setToolTip("播放/暂停 (快捷键: 空格)")
        self.markBtn = QPushButton("🔖")
        self.markBtn.setToolTip("标记当前位置 (快捷键: M)")
        self.backBtn = QPushButton("⏪")
        self.backBtn.setToolTip("回溯到标记点 (快捷键: B)")

        for btn in [self.openBtn, self.playBtn, self.markBtn, self.backBtn]:
            btn.setFixedSize(50, 40)
            btn.setFont(QFont("Arial", 14, QFont.Bold))

        # 进度条
        self.positionSlider = MarkedSlider(Qt.Horizontal)
        self.positionSlider.setRange(0, 1000)
        self.positionSlider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 6px;
                background: #444;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #fff;
                border: 1px solid #666;
                width: 12px;
                margin: -4px 0;
                border-radius: 6px;
            }
            QSlider::sub-page:horizontal {
                background: #00bfff;
                border-radius: 3px;
            }
        """)

        # 音量条
        self.volumeSlider = QSlider(Qt.Horizontal)
        self.volumeSlider.setRange(0, 100)
        self.volumeSlider.setValue(50)
        self.volumeSlider.setFixedWidth(100)
        self.volumeSlider.setToolTip("调节音量")
        self.volumeSlider.valueChanged.connect(self.setVolume)

        self.timeLabel = QLabel("00:00 / 00:00")
        self.timeLabel.setStyleSheet("color: white; font-size: 14px;")

        # 布局
        layout = QVBoxLayout()
        layout.addWidget(self.videoFrame)

        hbox_slider = QHBoxLayout()
        hbox_slider.addWidget(self.positionSlider)
        hbox_slider.addWidget(self.timeLabel)
        layout.addLayout(hbox_slider)

        hbox_controls = QHBoxLayout()
        hbox_controls.addStretch(1)
        hbox_controls.addWidget(self.openBtn)
        hbox_controls.addWidget(self.playBtn)
        hbox_controls.addWidget(self.markBtn)
        hbox_controls.addWidget(self.backBtn)
        hbox_controls.addWidget(QLabel("🔊"))
        hbox_controls.addWidget(self.volumeSlider)
        hbox_controls.addStretch(1)
        layout.addLayout(hbox_controls)

        self.setLayout(layout)

        # 信号
        self.openBtn.clicked.connect(self.openFile)
        self.playBtn.clicked.connect(self.togglePlay)
        self.markBtn.clicked.connect(self.markTime)
        self.backBtn.clicked.connect(self.backToMark)
        self.positionSlider.sliderMoved.connect(self.setPosition)

        # 定时器
        self.timer = QTimer(self)
        self.timer.setInterval(500)
        self.timer.timeout.connect(self.updateUI)
        self.timer.start()

        self.mark_time = None

        # 快捷键
        QShortcut(QKeySequence("Space"), self, self.togglePlay)
        QShortcut(QKeySequence("M"), self, self.markTime)
        QShortcut(QKeySequence("B"), self, self.backToMark)
        QShortcut(QKeySequence(Qt.Key_Left), self, self.seekBackward)
        QShortcut(QKeySequence(Qt.Key_Right), self, self.seekForward)

        # 默认音量
        self.setVolume(50)

        # 样式
        self.setStyleSheet("""
            QWidget {
                background-color: #222;
            }
            QPushButton {
                background-color: #333;
                color: white;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #555;
            }
        """)

    def load_last_dir(self):
        """从配置文件读取上次目录"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get("last_dir", os.path.expanduser("~"))
            except Exception:
                return os.path.expanduser("~")
        return os.path.expanduser("~")

    def save_last_dir(self):
        """保存当前目录到配置文件"""
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({"last_dir": self.last_dir}, f)
        except Exception as e:
            print("保存配置失败:", e)

    def openFile(self):
        filename, _ = QFileDialog.getOpenFileName(self, "选择视频或音频文件", self.last_dir)
        if filename:
            # 记住路径并保存
            self.last_dir = os.path.dirname(filename)
            self.save_last_dir()

            media = self.instance.media_new(filename)
            self.player.set_media(media)
            if sys.platform.startswith("win"):
                self.player.set_hwnd(self.videoFrame.winId())
            elif sys.platform.startswith("linux"):
                self.player.set_xwindow(self.videoFrame.winId())
            elif sys.platform == "darwin":
                self.player.set_nsobject(int(self.videoFrame.winId()))
            self.player.play()

    def togglePlay(self):
        if self.player.is_playing():
            self.player.pause()
            self.playBtn.setText("▶")
        else:
            self.player.play()
            self.playBtn.setText("⏸")

    def markTime(self):
        self.mark_time = self.player.get_time()
        if self.player.get_length() > 0:
            mark_pos = self.mark_time / self.player.get_length()
            self.positionSlider.setMark(mark_pos)

    def backToMark(self):
        if self.mark_time is not None:
            self.player.set_time(self.mark_time)

    def seekBackward(self):
        cur = self.player.get_time()
        self.player.set_time(max(cur - 5000, 0))

    def seekForward(self):
        cur = self.player.get_time()
        total = self.player.get_length()
        self.player.set_time(min(cur + 5000, total))

    def setPosition(self, value):
        if self.player.get_length() > 0:
            self.player.set_position(value / 1000.0)

    def setVolume(self, value):
        self.player.audio_set_volume(value)

    def updateUI(self):
        if self.player is not None and self.player.get_length() > 0:
            pos = self.player.get_position()
            self.positionSlider.setValue(int(pos * 1000))
            cur_time = self.player.get_time() // 1000
            total_time = self.player.get_length() // 1000
            self.timeLabel.setText(f"{self.formatTime(cur_time)} / {self.formatTime(total_time)}")

    def formatTime(self, seconds):
        m, s = divmod(seconds, 60)
        return f"{m:02d}:{s:02d}"


if __name__ == "__main__":
    app = QApplication(sys.argv)
    player = Player()
    player.show()
    sys.exit(app.exec_())
