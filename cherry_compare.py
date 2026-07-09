# -*- coding: utf-8 -*-
"""对比模式切换 (OpenRV 2.0)

视图节点:
  - defaultLayout: 平铺布局,通过 #RVLayoutGroup.layout.mode 控制(row/column/grid)
  - defaultStack: 堆叠复合,通过 #RVStack.composite.type 控制(over/add/difference)
  - defaultSequence: 序列播放(默认)
Wipe 工具: rvui.toggleWipe() (仅 defaultStack 下可用)
"""

from cherry_utils import show_warning, show_error


def _get_rvc():
    try:
        from rv import commands as rvc
        return rvc
    except ImportError:
        show_error("无法连接 RV。")
        return None


def _need_two_sources(rvc):
    if len(rvc.sources()) < 2:
        show_warning("⚠️ 需要至少 2 个媒体源才能对比。\n请先用「智能导入」加载两个文件。")
        return False
    return True


def _set_layout(mode):
    """切换到 defaultLayout 并设置布局模式(row/column/grid/packed)"""
    rvc = _get_rvc()
    if rvc is None or not _need_two_sources(rvc):
        return
    rvc.setViewNode("defaultLayout")
    try:
        rvc.setStringProperty("#RVLayoutGroup.layout.mode", [mode], True)
    except Exception as e:
        print("[Cherry] layout.mode 设置失败: {}".format(e))
    rvc.redraw()
    print("[Cherry] 布局 -> {}".format(mode))


def _set_stack_comp(ctype):
    """切换到 defaultStack 并设置复合类型(over/add/difference)"""
    rvc = _get_rvc()
    if rvc is None or not _need_two_sources(rvc):
        return
    try:
        rvc.setStringProperty("#RVStack.composite.type", [ctype], True)
    except Exception as e:
        print("[Cherry] composite.type 设置失败: {}".format(e))
    playing = rvc.isPlaying()
    if playing:
        rvc.stop()
    rvc.setViewNode("defaultStack")
    if playing:
        rvc.play()
    rvc.redraw()
    print("[Cherry] 复合 -> {}".format(ctype))


def side_by_side():
    """左右并排(Tile 行布局)"""
    _set_layout("row")


def stacked():
    """上下堆叠(Tile 列布局)"""
    _set_layout("column")


def overlay_mode():
    """叠加(加法混合,两视频叠加可见)"""
    _set_stack_comp("add")


def difference_mode():
    """差异高亮(Difference)"""
    _set_stack_comp("difference")


def wipe_mode():
    """A/B 擦除 — 切换 wipe 工具(仅 defaultStack 下可用)"""
    rvc = _get_rvc()
    if rvc is None or not _need_two_sources(rvc):
        return
    try:
        rvc.setStringProperty("#RVStack.composite.type", ["replace"], True)
    except Exception:
        pass
    rvc.setViewNode("defaultStack")
    try:
        from rv import runtime
        runtime.eval('rvui.toggleWipe();', [])
        print("[Cherry] Wipe 工具已切换")
    except Exception as e:
        show_warning("⚠️ 无法切换 Wipe 工具:\n{}\n\n可手动按 F6 键切换。".format(e))


def reset_view():
    """退出对比 — 回到 Sequence 序列视图"""
    rvc = _get_rvc()
    if rvc is None:
        return
    playing = rvc.isPlaying()
    if playing:
        rvc.stop()
    rvc.setViewNode("defaultSequence")
    if playing:
        rvc.play()
    rvc.redraw()
    print("[Cherry] 已退出对比模式")
