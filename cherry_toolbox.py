# -*- coding: utf-8 -*-
"""
Cherry RV 工具箱 — 入口模块 (OpenRV 2.0 MinorMode)
使用 RV 原生菜单系统，在菜单栏创建 "🎬 Cherry工具箱"
"""

from rv import rvtypes
import cherry_smart_import
import cherry_compare
import cherry_marks
import cherry_export
import cherry_hotkeys
from cherry_utils import show_info


def _wrap(func):
    """包装无参函数，使其接受 RV 传入的 event 参数。"""
    def wrapped(event=None):
        func()
    return wrapped


class CherryToolboxMode(rvtypes.MinorMode):
    """Cherry RV 工具箱 — 动画师专用导入导出工具集"""

    def __init__(self):
        rvtypes.MinorMode.__init__(self)
        menu = self._build_menu()
        self.init("cherry-toolbox", cherry_hotkeys.get_bindings(), None, menu)

    def _build_menu(self):
        return [
            ("🎬 Cherry工具箱", [
                ("📥 智能导入（自动识别格式）...",
                 _wrap(cherry_smart_import.smart_import_dialog), None, None),
                ("📥 一键加载「动画+参考」并对比...",
                 _wrap(cherry_smart_import.load_animation_and_reference), None, None),
                ("_", None),

                ("🔍 对比模式", [
                    ("👥 左右并排", _wrap(cherry_compare.side_by_side), None, None),
                    ("📐 上下堆叠", _wrap(cherry_compare.stacked), None, None),
                    ("↔️ A/B 擦除（滑动对比）", _wrap(cherry_compare.wipe_mode), None, None),
                    ("🔳 叠加（半透明）", _wrap(cherry_compare.overlay_mode), None, None),
                    ("🔴 差异高亮", _wrap(cherry_compare.difference_mode), None, None),
                    ("🔄 退出对比", _wrap(cherry_compare.reset_view), None, None),
                ]),
                ("_", None),

                ("🏷️ 标记管理", [
                    ("➕ 在当前帧添加标记...",
                     _wrap(cherry_marks.add_mark_dialog), None, None),
                    ("📋 查看所有标记...",
                     _wrap(cherry_marks.show_marks_dialog), None, None),
                    ("⬆ 跳到上一个标记", _wrap(cherry_marks.jump_prev_mark), None, None),
                    ("⬇ 跳到下一个标记", _wrap(cherry_marks.jump_next_mark), None, None),
                    ("🗑️ 删除当前帧标记",
                     _wrap(cherry_marks.delete_mark_at_current_frame), None, None),
                    ("🗑️ 清除全部标记",
                     _wrap(cherry_marks.clear_all_marks), None, None),
                    ("_", None),
                    ("📤 导出标记为 CSV...",
                     _wrap(cherry_marks.export_marks_csv), None, None),
                    ("📤 导出标记为 JSON...",
                     _wrap(cherry_marks.export_marks_json), None, None),
                    ("📥 从 CSV 导入标记...",
                     _wrap(cherry_marks.import_marks_csv), None, None),
                ]),
                ("_", None),

                ("🖼️ 导出当前帧截图...",
                 _wrap(cherry_export.export_current_frame), None, None),
                ("🖼️ 批量导出所有标记帧...",
                 _wrap(cherry_export.export_all_marked_frames), None, None),
                ("_", None),

                ("💾 保存会话文件...",
                 _wrap(cherry_export.save_session_as), None, None),
                ("📦 打包会话（含媒体，可分享）...",
                 _wrap(cherry_export.package_session), None, None),
                ("_", None),

                ("⌨️ 设置热键...", _wrap(cherry_hotkeys.settings_dialog), None, None),
                ("❓ 关于 Cherry 工具箱", self._show_about, None, None),
            ]),
        ]

    def _show_about(self, event=None):
        show_info(
            "🎬 Cherry RV 工具箱 v1.0\n\n"
            "专为三维动画师打造的 RV 导入导出工具集。\n\n"
            "功能：\n"
            "• 智能导入 — 自动识别 MOV/MP4/序列帧\n"
            "• 多模式对比 — 左右/上下/擦除/差异高亮\n"
            "• 标记管理 — 增删标记、导出 CSV/JSON\n"
            "• 批量导出 — 一键导出所有标记帧截图\n\n"
            "让 RV 变得简单好用 🍒"
        )


def createMode():
    """RV 会调用此函数来初始化模块。"""
    return CherryToolboxMode()
