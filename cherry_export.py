# -*- coding: utf-8 -*-
"""导出：当前帧 / 标记帧批量截图 / 会话保存 / 打包"""

import os, shutil
from cherry_utils import (
    get_save_file_dialog, get_folder_dialog, show_info, show_warning, show_error
)
from cherry_marks import get_all_marks


def _get_rvc():
    try:
        from rv import commands as rvc
        return rvc
    except ImportError:
        show_error("无法连接 RV。")
        return None


def export_current_frame():
    """导出当前帧为图片"""
    rvc = _get_rvc()
    if rvc is None:
        return
    frame = int(rvc.frame())
    fp = get_save_file_dialog(
        "导出当前帧", "frame_{:06d}.png".format(frame),
        "PNG (*.png);;JPEG (*.jpg);;EXR (*.exr);;TIFF (*.tif)"
    )
    if not fp:
        return
    try:
        rvc.exportCurrentFrame(fp)
        show_info("✅ 已导出第 {} 帧 →\n{}".format(frame, fp))
    except Exception as e:
        show_error("导出失败:\n{}".format(e))


def export_all_marked_frames():
    """批量导出所有标记帧"""
    rvc = _get_rvc()
    if rvc is None:
        return
    marks = get_all_marks()
    if not marks:
        show_info("没有标记。请先在需要的位置添加标记。")
        return
    folder = get_folder_dialog("选择导出文件夹")
    if not folder:
        return

    ok = 0
    fail = []
    for frame, name in marks:
        safe = "".join(c for c in name if c.isalnum() or c in '._- ()')
        fname = os.path.join(folder, "frame_{:06d}_{}.png".format(frame, safe))
        try:
            rvc.setFrame(frame)
            rvc.exportCurrentFrame(fname)
            ok += 1
        except Exception as e:
            fail.append((frame, str(e)))

    if fail:
        show_warning("⚠️ 完成：{} 成功 / {} 失败\n保存至: {}".format(ok, len(fail), folder))
    else:
        show_info("✅ 全部 {} 帧已导出 →\n{}".format(ok, folder))


def save_session_as():
    """另存会话文件"""
    rvc = _get_rvc()
    if rvc is None:
        return
    fp = get_save_file_dialog("保存会话", "session.rv", "RV 会话 (*.rv)")
    if not fp:
        return
    try:
        rvc.saveSession(fp)
        show_info("✅ 会话已保存 →\n{}".format(fp))
    except Exception as e:
        show_error("保存失败:\n{}".format(e))


def package_session():
    """打包会话 + 媒体 → 可分享给同事"""
    rvc = _get_rvc()
    if rvc is None:
        return
    folder = get_folder_dialog("选择打包输出文件夹")
    if not folder:
        return

    Qt = None
    try:
        from PySide2 import QtWidgets as Qt
    except ImportError:
        pass

    pkg_name = "Cherry_Package"
    if Qt:
        text, ok = Qt.QInputDialog.getText(None, "打包名称", "输入子文件夹名:", text=pkg_name)
        if ok:
            pkg_name = text
    else:
        t = input("子文件夹名: ").strip()
        if t:
            pkg_name = t

    pkg_dir = os.path.join(folder, pkg_name)
    os.makedirs(pkg_dir, exist_ok=True)

    sp = os.path.join(pkg_dir, "session.rv")
    try:
        rvc.saveSession(sp)
    except Exception as e:
        show_error("保存会话失败:\n{}".format(e))
        return

    # 复制媒体
    media_dir = os.path.join(pkg_dir, "media")
    os.makedirs(media_dir, exist_ok=True)
    copied = 0
    try:
        for src in rvc.sources():
            try:
                media_tuple = rvc.sourceMedia(src)
                mp = media_tuple._0 if hasattr(media_tuple, '_0') else media_tuple[0]
                if mp and os.path.exists(mp):
                    dest = os.path.join(media_dir, os.path.basename(mp))
                    if not os.path.exists(dest):
                        shutil.copy2(mp, dest)
                        copied += 1
            except Exception:
                pass
    except Exception as e:
        print("[Cherry] 复制媒体出错: {}".format(e))

    show_info(
        "✅ 打包完成！\n\n📁 {}/\n"
        "   ├── session.rv\n"
        "   └── media/ (已复制 {} 个文件)\n\n"
        "把整个文件夹发给同事即可。".format(pkg_dir, copied)
    )
