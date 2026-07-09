# -*- coding: utf-8 -*-
"""自定义热键配置 (OpenRV 2.0)

从 ~/.cherry_rv_hotkeys.json 读取用户键位,提供设置对话框。
无配置文件时使用默认键位。保存后需重启 RV 生效。
"""

import os, json
from cherry_utils import show_info, show_warning


_HOTKEYS_FILE = os.path.join(os.path.expanduser("~"), ".cherry_rv_hotkeys.json")

# (功能ID, 显示名, 默认热键, 模块名, 函数名)
HOTKEY_FUNCTIONS = [
    ("smart_import",  "智能导入",     "control--shift--i", "cherry_smart_import", "smart_import_dialog"),
    ("add_mark",      "添加标记",     "j",                 "cherry_marks",        "add_mark_dialog"),
    ("show_marks",    "查看标记列表", "k",                 "cherry_marks",        "show_marks_dialog"),
    ("export_frame",  "导出当前帧",   "control--shift--e", "cherry_export",       "export_current_frame"),
    ("side_by_side",  "左右并排",     "control--shift--1", "cherry_compare",      "side_by_side"),
    ("stacked",       "上下堆叠",     "control--shift--2", "cherry_compare",      "stacked"),
    ("reset_view",    "退出对比",     "control--shift--0", "cherry_compare",      "reset_view"),
]


def _wrap(func):
    def wrapper(event=None):
        func()
    return wrapper


def _load_config():
    """返回 {功能ID: 热键字符串} 字典,无配置文件则用默认值"""
    defaults = {fid: key for fid, _, key, _, _ in HOTKEY_FUNCTIONS}
    try:
        if os.path.exists(_HOTKEYS_FILE):
            with open(_HOTKEYS_FILE, 'r', encoding='utf-8') as f:
                user = json.load(f)
            defaults.update(user)
    except Exception:
        pass
    return defaults


def _save_config(config):
    try:
        with open(_HOTKEYS_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("[Cherry] 保存热键配置失败: {}".format(e))


def get_bindings():
    """供 cherry_toolbox.py 的 init() 调用,返回 globalBindings 列表"""
    config = _load_config()
    bindings = []
    for fid, desc, default_key, module_name, func_name in HOTKEY_FUNCTIONS:
        key = config.get(fid, default_key)
        try:
            mod = __import__(module_name)
            func = getattr(mod, func_name)
            bindings.append(("key-down--" + key, _wrap(func), "Cherry: " + desc))
        except Exception as e:
            print("[Cherry] 绑定热键失败 {} -> {}: {}".format(fid, key, e))
    return bindings


def _format_key_for_display(key_str):
    """将 'control--shift--j' 转为 'Ctrl+Shift+J' 供显示"""
    parts = key_str.split("--")
    result = []
    for p in parts:
        if p == "control":
            result.append("Ctrl")
        elif p == "shift":
            result.append("Shift")
        elif p == "alt":
            result.append("Alt")
        else:
            result.append(p.upper())
    return "+".join(result)


def _qt_key_to_rv(event):
    """将 Qt QKeyEvent 转换为 RV 键字符串(如 'control--shift--j')"""
    from PySide2 import QtCore

    mods = []
    if event.modifiers() & QtCore.Qt.ControlModifier:
        mods.append("control")
    if event.modifiers() & QtCore.Qt.ShiftModifier:
        mods.append("shift")
    if event.modifiers() & QtCore.Qt.AltModifier:
        mods.append("alt")

    key = event.key()

    if 65 <= key <= 90:
        key_str = chr(key).lower()
    elif 48 <= key <= 57:
        key_str = chr(key)
    elif 0x01000030 <= key <= 0x01000039:
        key_str = "f" + str(key - 0x0100002f)
    elif key == QtCore.Qt.Key_Left:
        key_str = "left"
    elif key == QtCore.Qt.Key_Right:
        key_str = "right"
    elif key == QtCore.Qt.Key_Up:
        key_str = "up"
    elif key == QtCore.Qt.Key_Down:
        key_str = "down"
    elif key == QtCore.Qt.Key_Space:
        key_str = " "
    elif key == QtCore.Qt.Key_Tab:
        key_str = "tab"
    else:
        return None

    mods.append(key_str)
    return "--".join(mods)


def settings_dialog():
    """打开热键设置对话框"""
    try:
        from PySide2 import QtWidgets, QtCore
    except ImportError:
        show_warning("无法加载 PySide2,热键设置不可用。")
        return

    config = _load_config()

    dlg = QtWidgets.QDialog(None)
    dlg.setWindowTitle("Cherry 热键设置")
    dlg.resize(420, 360)
    layout = QtWidgets.QVBoxLayout(dlg)
    layout.addWidget(QtWidgets.QLabel("双击功能行 → 按下想要的键 → 保存后重启 RV 生效"))

    list_widget = QtWidgets.QListWidget()
    items_data = []

    def refresh_list():
        list_widget.clear()
        items_data.clear()
        for fid, desc, default_key, _, _ in HOTKEY_FUNCTIONS:
            key = config.get(fid, default_key)
            display = _format_key_for_display(key)
            list_widget.addItem("{:<14s}  →  {}".format(desc, display))
            items_data.append((fid, desc, key))

    refresh_list()
    layout.addWidget(list_widget)

    def on_double_click(item):
        row = list_widget.row(item)
        if row < 0 or row >= len(items_data):
            return
        fid, desc, current_key = items_data[row]

        capture = QtWidgets.QDialog(dlg)
        capture.setWindowTitle("修改热键")
        capture.setModal(True)
        capture.setMinimumWidth(320)
        cl = QtWidgets.QVBoxLayout(capture)
        cl.addWidget(QtWidgets.QLabel(
            "为「{}」设置热键\n\n当前: {}\n\n请按下想要的快捷键\n(ESC 取消)".format(
                desc, _format_key_for_display(current_key)
            )
        ))
        hint = QtWidgets.QLabel("支持:字母/数字/F1-F10/方向键 + Ctrl/Shift/Alt")
        hint.setStyleSheet("color: gray; font-size: 11px;")
        cl.addWidget(hint)

        result_key = [None]

        def on_key(event):
            if event.key() == QtCore.Qt.Key_Escape:
                capture.reject()
                return
            rv_key = _qt_key_to_rv(event)
            if rv_key is None:
                return
            for other_fid, other_desc, other_key in items_data:
                if other_fid != fid and other_key == rv_key:
                    QtWidgets.QMessageBox.warning(
                        capture, "冲突",
                        "「{}」已使用此热键。\n请选其他键。".format(other_desc)
                    )
                    return
            result_key[0] = rv_key
            capture.accept()

        capture.keyPressEvent = on_key
        if capture.exec_() == QtWidgets.QDialog.Accepted and result_key[0]:
            config[fid] = result_key[0]
            refresh_list()

    list_widget.itemDoubleClicked.connect(on_double_click)

    bl = QtWidgets.QHBoxLayout()
    bl.addStretch()

    reset_btn = QtWidgets.QPushButton("恢复默认")

    def on_reset():
        config.clear()
        for fid, _, key, _, _ in HOTKEY_FUNCTIONS:
            config[fid] = key
        refresh_list()

    reset_btn.clicked.connect(on_reset)
    bl.addWidget(reset_btn)

    save_btn = QtWidgets.QPushButton("保存")

    def on_save():
        _save_config(config)
        show_info("✅ 热键已保存!\n请重启 RV 使新热键生效。")
        dlg.accept()

    save_btn.clicked.connect(on_save)
    bl.addWidget(save_btn)

    cancel_btn = QtWidgets.QPushButton("取消")
    cancel_btn.clicked.connect(dlg.reject)
    bl.addWidget(cancel_btn)

    layout.addLayout(bl)
    dlg.exec_()
