# AV Player for Language Learning 🎥
基于 PyQt5 + VLC 的语言学习播放器

---

## ✨ Features | 功能
- Play common video/audio files  
  播放常见视频/音频文件  
- Play / Pause (Shortcut: Space)  
  播放 / 暂停（快捷键：空格）  
- Add Marker (Shortcut: M)  
  添加标记点（快捷键：M）  
- Jump Back to Marker (Shortcut: B)  
  回到标记点（快捷键：B）  
- Seek Forward / Backward 5s (Shortcut: ← / →)  
  快退 / 快进 5 秒（快捷键：← / →）  
- Save last opened folder automatically  
  自动保存上次打开的文件夹  
- Volume control  
  音量调节  

---

## 🛠 Requirements | 系统要求
- Installed [VLC Player](https://www.videolan.org/vlc/)  
  需要安装 VLC 播放器  

**Windows**  
- 修改 `player.py` 中的 VLC 路径，例如：  
  ```python
  os.add_dll_directory(r"C:\Program Files\VideoLAN\VLC")
