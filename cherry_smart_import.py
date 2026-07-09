# -*- coding: utf-8 -*-
"""智能导入 — 自动识别 MOV/MP4/序列帧"""

import os
from cherry_utils import (
    detect_sequence_from_file, detect_media_type,
    get_open_file_dialog, show_info, show_warning, show_error
)


def _get_rvc():
    try:
        from rv import commands as rvc
        return rvc
    except ImportError:
        show_error("无法连接 RV，请确认 RV 正在运行。")
        return None


def smart_import_dialog():
    """弹出文件选择框 → 自动识别并导入"""
    filepath = get_open_file_dialog(
        "选择媒体文件（视频或序列帧的任意一帧）",
        "视频 (*.mov *.mp4 *.avi *.mxf *.mkv);;"
        "图像序列 - 选任意一帧 (*.png *.exr *.jpg *.jpeg);;"
        "所有文件 (*)"
    )
    if filepath:
        smart_import(filepath)


def smart_import(filepath):
    """智能导入一个媒体文件到 RV"""
    rvc = _get_rvc()
    if rvc is None:
        return

    mtype = detect_media_type(filepath)

    if mtype == 'movie':
        try:
            rvc.addSource(filepath)
            show_info("✅ 已加载视频:\n{}".format(os.path.basename(filepath)))
        except Exception as e:
            show_error("加载视频失败:\n{}".format(e))

    elif mtype == 'sequence':
        info = detect_sequence_from_file(filepath)
        rv_src = info['rv_source']
        first, last = info['first_frame'], info['last_frame']
        try:
            rvc.addSourceVerbose(rv_src, first, last)
        except Exception:
            try:
                rvc.addSource(rv_src)
            except Exception as e2:
                show_error("加载序列帧失败:\n{}".format(e2))
                return
        show_info(
            "✅ 已加载序列帧:\n"
            "{}.{}\n"
            "帧范围: {} → {}（共 {} 帧）".format(
                info['base_name'], info['extension'],
                first, last, info['frame_count']
            )
        )

    elif mtype == 'image':
        try:
            rvc.addSource(filepath)
            show_info("✅ 已加载单张图片:\n{}".format(os.path.basename(filepath)))
        except Exception as e:
            show_error("加载失败:\n{}".format(e))

    else:
        show_warning("⚠️ 无法识别的格式。\n支持: MOV, MP4, AVI, MXF, PNG, EXR, JPG, TIFF, DPX")


def load_animation_and_reference():
    """一键加载「动画 + 参考」→ 自动左右对比"""
    rvc = _get_rvc()
    if rvc is None:
        return

    show_info("📌 第 1 步：选择你的【动画文件】")

    anim = get_open_file_dialog(
        "第 1 步：选择动画文件",
        "视频 (*.mov *.mp4 *.avi);;图像序列 (*.png *.exr *.jpg);;所有文件 (*)"
    )
    if not anim:
        return

    show_info("📌 第 2 步：选择【参考视频】")

    ref = get_open_file_dialog(
        "第 2 步：选择参考视频",
        "视频 (*.mov *.mp4 *.avi);;图像序列 (*.png *.exr *.jpg);;所有文件 (*)"
    )
    if not ref:
        return

    # 加载动画
    a_type = detect_media_type(anim)
    if a_type == 'sequence':
        info = detect_sequence_from_file(anim)
        try:
            rvc.addSourceVerbose(info['rv_source'], info['first_frame'], info['last_frame'])
        except Exception:
            rvc.addSource(info['rv_source'])
    else:
        rvc.addSource(anim)

    # 加载参考
    r_type = detect_media_type(ref)
    if r_type == 'sequence':
        info = detect_sequence_from_file(ref)
        try:
            rvc.addSourceVerbose(info['rv_source'], info['first_frame'], info['last_frame'])
        except Exception:
            rvc.addSource(info['rv_source'])
    else:
        rvc.addSource(ref)

    # 自动左右对比
    from cherry_compare import side_by_side
    side_by_side()

    show_info("✅ 完成！动画与参考已加载，左右对比模式已开启。")
