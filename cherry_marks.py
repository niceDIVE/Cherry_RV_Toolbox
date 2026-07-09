# -*- coding: utf-8 -*-
"""标记管理 (OpenRV 2.0)

基于 markFrame/markedFrames/isMarked + Python 字典存储名称。
OpenRV 2.0 的标记只有帧号,无名称字段,名称由本地 JSON 补充存储。
"""

import csv, json, os
from cherry_utils import (
    get_save_file_dialog, get_open_file_dialog, input_text_dialog,
    show_info, show_warning, show_error
)

_MARKS_FILE = os.path.join(os.path.expanduser("~"), ".cherry_rv_marks.json")
_names = {}


def _get_rvc():
    try:
        from rv import commands as rvc
        return rvc
    except ImportError:
        show_error("无法连接 RV。")
        return None


def _load_names():
    global _names
    try:
        if os.path.exists(_MARKS_FILE):
            with open(_MARKS_FILE, 'r', encoding='utf-8') as f:
                _names = {int(k): v for k, v in json.load(f).items()}
    except Exception:
        _names = {}


def _save_names():
    try:
        with open(_MARKS_FILE, 'w', encoding='utf-8') as f:
            json.dump({str(k): v for k, v in _names.items()}, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print("[Cherry] 保存标记名称失败: {}".format(e))


_load_names()


# ============ 获取所有标记 ============

def get_all_marks():
    """返回 [(frame, name), ...]"""
    rvc = _get_rvc()
    if rvc is None:
        return []
    try:
        frames = list(rvc.markedFrames())
        frames.sort()
        return [(int(f), _names.get(int(f), "Frame_{}".format(int(f)))) for f in frames]
    except Exception as e:
        print("[Cherry] 获取标记失败: {}".format(e))
        return []


# ============ 添加标记 ============

def add_mark_dialog():
    rvc = _get_rvc()
    if rvc is None:
        return
    frame = int(rvc.frame())
    note = input_text_dialog("添加标记", "在第 {} 帧添加标记\n备注（可选）：".format(frame), "")
    if note is None:
        return
    name = note.strip() or "Frame_{}".format(frame)
    try:
        rvc.markFrame(frame, True)
        _names[frame] = name
        _save_names()
        show_info("✅ 已在第 {} 帧添加标记：「{}」".format(frame, name))
    except Exception as e:
        show_error("添加标记失败:\n{}".format(e))


def _add_mark(rvc, frame, name):
    """供 import_marks_csv 调用"""
    try:
        rvc.markFrame(frame, True)
        _names[frame] = name
        _save_names()
    except Exception as e:
        print("[Cherry] 添加标记 {} 失败: {}".format(frame, e))


# ============ 查看标记 ============

def _get_qt():
    try:
        from PySide2 import QtWidgets
        return QtWidgets
    except ImportError:
        return None


def show_marks_dialog():
    rvc = _get_rvc()
    if rvc is None:
        return
    marks = get_all_marks()
    if not marks:
        show_info("📋 当前没有任何标记。\n\n在播放时按 M 键，或使用「添加标记」来创建。")
        return

    Qt = _get_qt()
    if Qt:
        dlg = Qt.QDialog(None)
        dlg.setWindowTitle("标记列表")
        dlg.resize(450, 380)
        layout = Qt.QVBoxLayout(dlg)
        layout.addWidget(Qt.QLabel("共 {} 个标记 — 双击跳转".format(len(marks))))
        lw = Qt.QListWidget()
        for f, n in marks:
            lw.addItem("帧 {:>6}  |  {}".format(f, n))
        layout.addWidget(lw)

        def on_dbl_click(item):
            import re
            m = re.search(r'\d+', item.text())
            if m:
                rvc.setFrame(int(m.group()))
            dlg.accept()

        lw.itemDoubleClicked.connect(on_dbl_click)
        btn = Qt.QPushButton("关闭")
        btn.clicked.connect(dlg.accept)
        bl = Qt.QHBoxLayout()
        bl.addStretch()
        bl.addWidget(btn)
        layout.addLayout(bl)
        dlg.exec_()
    else:
        lines = ["  帧 {:>6} → {}".format(f, n) for f, n in marks]
        show_info("📋 标记列表:\n\n" + "\n".join(lines))


# ============ 导航 ============

def jump_prev_mark():
    rvc = _get_rvc()
    if rvc is None:
        return
    try:
        from rv import runtime
        runtime.eval('rvui.previousMarkedFrame();', [])
    except Exception:
        marks = get_all_marks()
        cur = int(rvc.frame())
        prev = [f for f, _ in marks if f < cur]
        if prev:
            rvc.setFrame(max(prev))
        else:
            show_info("没有更早的标记了。")


def jump_next_mark():
    rvc = _get_rvc()
    if rvc is None:
        return
    try:
        from rv import runtime
        runtime.eval('rvui.nextMarkedFrame();', [])
    except Exception:
        marks = get_all_marks()
        cur = int(rvc.frame())
        nxt = [f for f, _ in marks if f > cur]
        if nxt:
            rvc.setFrame(min(nxt))
        else:
            show_info("没有更晚的标记了。")


# ============ 删除 / 清除 ============

def delete_mark_at_current_frame():
    rvc = _get_rvc()
    if rvc is None:
        return
    f = int(rvc.frame())
    try:
        if rvc.isMarked(f):
            rvc.markFrame(f, False)
            _names.pop(f, None)
            _save_names()
            show_info("已删除第 {} 帧的标记。".format(f))
        else:
            show_warning("第 {} 帧没有标记。".format(f))
    except Exception as e:
        show_error("删除标记失败:\n{}".format(e))


def clear_all_marks():
    rvc = _get_rvc()
    if rvc is None:
        return
    Qt = _get_qt()
    if Qt:
        r = Qt.QMessageBox.question(None, "确认", "确定清除所有标记？",
                                    Qt.QMessageBox.Yes | Qt.QMessageBox.No)
        if r != Qt.QMessageBox.Yes:
            return
    else:
        if input("确定清除？(y/n): ").lower() != 'y':
            return
    try:
        for f in rvc.markedFrames():
            rvc.markFrame(int(f), False)
        _names.clear()
        _save_names()
        show_info("已清除所有标记。")
    except Exception as e:
        show_error("失败: {}".format(e))


# ============ 导出 / 导入 ============

def export_marks_csv():
    marks = get_all_marks()
    if not marks:
        show_info("没有标记可导出。")
        return
    fp = get_save_file_dialog("导出标记 CSV", "marks.csv", "CSV (*.csv)")
    if not fp:
        return
    try:
        with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['帧号', '标记名称', '时间码(24fps)'])
            for frame, name in marks:
                s = frame / 24.0
                tc = "{:02d}:{:02d}:{:06.3f}".format(int(s // 3600), int((s % 3600) // 60), s % 60)
                w.writerow([frame, name, tc])
        show_info("✅ 已导出 {} 个标记 →\n{}".format(len(marks), fp))
    except Exception as e:
        show_error("导出失败: {}".format(e))


def export_marks_json():
    marks = get_all_marks()
    if not marks:
        show_info("没有标记可导出。")
        return
    fp = get_save_file_dialog("导出标记 JSON", "marks.json", "JSON (*.json)")
    if not fp:
        return
    try:
        data = {'total': len(marks), 'marks': [{'frame': f, 'name': n} for f, n in marks]}
        with open(fp, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        show_info("✅ 已导出 {} 个标记 →\n{}".format(len(marks), fp))
    except Exception as e:
        show_error("导出失败: {}".format(e))


def import_marks_csv():
    rvc = _get_rvc()
    if rvc is None:
        return
    fp = get_open_file_dialog("选择标记 CSV", "CSV (*.csv);;所有文件 (*)")
    if not fp:
        return
    try:
        imported = 0
        with open(fp, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader, None)
            for row in reader:
                if row:
                    try:
                        frame = int(row[0])
                        name = row[1] if len(row) > 1 else "Frame_{}".format(frame)
                        _add_mark(rvc, frame, name)
                        imported += 1
                    except ValueError:
                        continue
        show_info("✅ 已导入 {} 个标记。".format(imported))
    except Exception as e:
        show_error("导入失败: {}".format(e))
