# -*- coding: utf-8 -*-
"""工具函数：序列检测、对话框、消息提示"""

import os, re, glob


def detect_sequence_from_file(filepath):
    """检测文件是否属于序列帧，返回序列信息"""
    directory = os.path.dirname(filepath) or "."
    filename = os.path.basename(filepath)

    patterns = [
        re.compile(r'^(.+?)\.(\d{2,})\.(png|exr|jpg|jpeg|tif|tiff|dpx|tga)$', re.I),
        re.compile(r'^(.+?)_(\d{2,})\.(png|exr|jpg|jpeg|tif|tiff|dpx|tga)$', re.I),
        re.compile(r'^(.+[^\d])(\d{2,})\.(png|exr|jpg|jpeg|tif|tiff|dpx|tga)$', re.I),
    ]

    for pat in patterns:
        m = pat.match(filename)
        if m:
            base = m.group(1).rstrip('._-')
            frame_str = m.group(2)
            ext = m.group(3).lower()
            padding = len(frame_str)

            all_files = os.listdir(directory)
            frames = []
            for f in all_files:
                for p in patterns:
                    mm = p.match(f)
                    if mm and mm.group(1).rstrip('._-') == base and mm.group(3).lower() == ext:
                        frames.append(int(mm.group(2)))
                        break

            if len(frames) >= 2:
                frames.sort()
                return {
                    'is_sequence': True,
                    'directory': directory,
                    'base_name': base,
                    'extension': ext,
                    'first_frame': frames[0],
                    'last_frame': frames[-1],
                    'frame_count': len(frames),
                    'padding': padding,
                    'rv_source': os.path.join(directory, base + '.#.' + ext).replace('\\', '/'),
                }

    return {'is_sequence': False, 'filepath': filepath}


def detect_media_type(filepath):
    """检测媒体类型: movie / sequence / image / unknown"""
    ext = os.path.splitext(filepath)[1].lower()
    movie_exts = {'.mov', '.mp4', '.avi', '.mxf', '.m4v', '.mkv', '.webm'}
    image_exts = {'.png', '.exr', '.jpg', '.jpeg', '.tif', '.tiff', '.dpx', '.tga', '.bmp'}

    if ext in movie_exts:
        return 'movie'
    elif ext in image_exts:
        info = detect_sequence_from_file(filepath)
        return 'sequence' if info['is_sequence'] else 'image'
    return 'unknown'


# ---- 对话框辅助 ----

def _get_qt():
    try:
        from PySide2 import QtWidgets
        return QtWidgets
    except ImportError:
        return None


def show_info(msg):
    Qt = _get_qt()
    if Qt:
        Qt.QMessageBox.information(None, "Cherry 工具箱", str(msg))
    else:
        print("[Cherry] {}".format(msg))


def show_warning(msg):
    Qt = _get_qt()
    if Qt:
        Qt.QMessageBox.warning(None, "Cherry 工具箱", str(msg))
    else:
        print("[Cherry ⚠️] {}".format(msg))


def show_error(msg):
    Qt = _get_qt()
    if Qt:
        Qt.QMessageBox.critical(None, "Cherry 工具箱", str(msg))
    else:
        print("[Cherry ❌] {}".format(msg))


def get_open_file_dialog(title, filters="所有文件 (*)"):
    Qt = _get_qt()
    if Qt:
        filepath, _ = Qt.QFileDialog.getOpenFileName(None, title, "", filters)
        return filepath if filepath else None
    return input("{}:\n路径: ".format(title)).strip() or None


def get_save_file_dialog(title, default_name="", filters="所有文件 (*)"):
    Qt = _get_qt()
    if Qt:
        filepath, _ = Qt.QFileDialog.getSaveFileName(None, title, default_name, filters)
        return filepath if filepath else None
    return input("{}:\n路径: ".format(title)).strip() or None


def get_folder_dialog(title=""):
    Qt = _get_qt()
    if Qt:
        folder = Qt.QFileDialog.getExistingDirectory(None, title)
        return folder if folder else None
    return input("{}:\n路径: ".format(title)).strip() or None


def input_text_dialog(title, label, default=""):
    Qt = _get_qt()
    if Qt:
        text, ok = Qt.QInputDialog.getText(None, title, label, text=default)
        return text if ok else None
    return input("{} - {}: ".format(title, label)).strip() or None
