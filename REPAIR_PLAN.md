# Cherry RV 工具箱 — 修复指挥计划书

> 本文档供执行修复的 Agent 使用。所有 API 均已通过阅读 OpenRV 2.0 安装目录中的
> `rv_commands_setup.py`(绑定表)、`rvui.mu`、`extra_commands.mu`、`Composite_edit_mode.mu`
> 及 OpenRV 自带 Python 参考包(`source_setup.py`、`annot_tools.py`、`otio_reader.py` 等)
> 交叉验证确认。

---

## 0. 概述

### 0.1 背景

Cherry RV 工具箱代码基于 Autodesk 商业 RV API 编写,但运行环境是 OpenRV 2.0,
两者命令体系不同,导致菜单可加载但核心业务功能全部失效。

### 0.2 关键路径

| 用途 | 路径 |
|---|---|
| OpenRV 安装根目录 | `F:\Open RV 2.0\v2.0.0` |
| **API 绑定表**(最重要) | `F:\Open RV 2.0\v2.0.0\PlugIns\Python\rv_commands_setup.py` |
| Mu 命令实现源码 | `F:\Open RV 2.0\v2.0.0\PlugIns\Mu\` |
| RV 原生 UI/菜单(Mu) | `F:\Open RV 2.0\v2.0.0\PlugIns\Mu\rvui.mu` (7109 行) |
| extra_commands 实现 | `F:\Open RV 2.0\v2.0.0\PlugIns\Mu\extra_commands.mu` (1127 行) |
| Python 参考包目录 | `F:\Open RV 2.0\v2.0.0\PlugIns\Python\` |
| 工具箱源码目录 | `E:\RV Mod\Cherry_RV_Toolbox\` |
| 工具箱已安装副本 | `F:\Open RV 2.0\v2.0.0\PlugIns\Python\cherry_*.py` |

### 0.3 API 绑定机制(必读)

`rv.commands` 和 `rv.extra_commands` 本身是**空 Python 模块**。
`rv_commands_setup.py` 在启动时通过 `pymu.MuSymbol` 把 Mu 函数逐个绑定上去:

```python
# rv_commands_setup.py:444-462
def bind_symbols(symbol_list, module_name, mod):
    for sym in symbol_list:
        s = MuSymbol(module_name + "." + sym)
        setattr(mod, sym, s)

bind_symbols(all_mu_commands, "commands", rv.commands)
bind_symbols(all_extra_commands, "extra_commands", rv.extra_commands)
```

**只有出现在 `all_mu_commands` / `all_extra_commands` 列表中的函数才能从 Python 调用。**
不在列表中的函数调用会报 `AttributeError`。

`rv/extra_commands.py` 本身只有 7 行(一个 `__dummy__` 函数),所有真实函数靠上述绑定注入。

### 0.4 已完成的修复

- ✅ `cherry_compare.py` — 对比模式已修复(本文档不涉及)
- ✅ 已同步到安装目录 `F:\Open RV 2.0\v2.0.0\PlugIns\Python\cherry_compare.py`

---

## 1. API 速查表(已确认)

### 1.1 rv.commands 可用函数(摘录,完整列表见 rv_commands_setup.py:13-308)

| 函数 | 签名(Mu) | Python 调用示例 | 来源验证 |
|---|---|---|---|
| `addSource` | `(void; string path)` | `rvc.addSource(filepath)` | rvui.mu:5276, rv_commands_setup.py:179 |
| `addSourceVerbose` | `(void; string path, int start, int end)` | `rvc.addSourceVerbose(path, first, last)` | rv_commands_setup.py:182 |
| `addSources` | `(void; string[] paths, string context)` | `rvc.addSources([path], "drop")` | rvui.mu:5276 |
| `setViewNode` | `(void; string name)` | `rvc.setViewNode("defaultLayout")` | rvui.mu:5818 |
| `setStringProperty` | `(void; string prop, string[] vals, bool push)` | `rvc.setStringProperty("#RVStack.composite.type", ["over"], True)` | ocio_source_setup.py:167 |
| `getStringProperty` | `(string[]; string prop)` | `rvc.getStringProperty("#RVStack.composite.type")` | Composite_edit_mode.mu:62 |
| `setIntProperty` | `(void; string prop, int[] vals, bool push)` | `rvc.setIntProperty("#Session.matte.show", [1], True)` | custom_mattes.py:55 |
| `markFrame` | `(void; int frame, bool on)` | `rvc.markFrame(frame, True)` | rvui.mu:2547 |
| `isMarked` | `(bool; int frame)` | `rvc.isMarked(frame)` | rvui.mu:2547 |
| `markedFrames` | `(int[];)` | `rvc.markedFrames()` | rvui.mu:1612 |
| `setFrame` | `(void; int frame)` | `rvc.setFrame(frame)` | rv_commands_setup.py:44 |
| `frame` | `(int;)` | `rvc.frame()` | rv_commands_setup.py:75 |
| `sources` | `(string[];)` | `rvc.sources()` | rvui.mu:5274 |
| `sourceMedia` | `((string,string); string node)` | `rvc.sourceMedia(node)` — 返回元组,`._0` 或 `[0]` 是路径 | rvui.mu:5416 |
| `sourceMediaInfo` | `(SourceMediaInfo; string node, string media=nil)` | `rvc.sourceMediaInfo(node, None)` — 返回 dict | source_setup.py:74, otio_reader.py:638 |
| `sourceMediaInfoList` | `([SourceMediaInfo]; string node)` | `rvc.sourceMediaInfoList(node)` — 返回 dict 列表 | annot_tools.py:55 |
| `exportCurrentFrame` | `(void; string filename)` | `rvc.exportCurrentFrame(fp)` | rvui.mu:4430 |
| `exportCurrentSourceFrame` | `(void; string filename)` | `rvc.exportCurrentSourceFrame(fp)` | rvui.mu:6037 |
| `saveSession` | `(void; string path)` | `rvc.saveSession(fp)` | rv_commands_setup.py:104 |
| `isPlaying` | `(bool;)` | `rvc.isPlaying()` | rv_commands_setup.py:224 |
| `stop` / `play` / `redraw` | `(void;)` | `rvc.stop()` 等 | — |
| `propertyExists` | `(bool; string prop)` | `rvc.propertyExists(prop)` | SequenceGroup_edit_mode.mu:58 |
| `nodeType` | `(string; string node)` | `rvc.nodeType("defaultStack")` → `"RVStackGroup"` | rvui.mu:1902 |
| `activateMode` / `deactivateMode` | `(void; string name)` | `rvc.activateMode("wipe")` | rv_commands_setup.py:230,220 |
| `sequenceOfFile` | `(???; string path)` | 序列检测工具函数 | rv_commands_setup.py:28 |
| `existingFramesInSequence` | `(???; ...)` | 序列帧枚举 | rv_commands_setup.py:253 |

### 1.2 rv.extra_commands 可用函数(实际绑定,rv_commands_setup.py:311-380)

注意:**列表里没有 `addMark`、`marks`、`previousMark`、`nextMark`、`deleteMarkAtFrame`、`clearMarks`**。

可用的有:`associatedNode`、`setUIName`、`uiName`、`togglePlay`、`toggleFullScreen`、
`stepForward1`、`stepBackward1`、`stepForward10`、`stepBackward10`、`stepForward100`、`stepBackward100`、
`displayFeedback`、`numFrames`、`sourceFrame`、`nodesInEvalPath`、`isSessionEmpty`、
`topLevelGroup`、`cycleNodeInputs` 等。

### 1.3 不可用函数(商业 RV 有,OpenRV 2.0 无)→ 必须替换

| 不可用函数 | cherry 代码位置 | 替换方案 |
|---|---|---|
| `rvc.writeFile(fp, frame)` | cherry_export.py:33,58 | `rvc.setFrame(frame)` + `rvc.exportCurrentFrame(fp)` |
| `rvc.sourceNames()` | cherry_compare.py:22, cherry_export.py:124 | `rvc.sources()` |
| `rvc.sourceMediaPath(src)` | cherry_export.py:126 | `rvc.sourceMedia(src)` 取 `._0`/`[0]`,或 `rvc.sourceMediaInfo(src, None)` |
| `rve.addMark(name)` | cherry_marks.py:67 | `rvc.markFrame(frame, True)` |
| `rve.marks()` | cherry_marks.py:29 | `rvc.markedFrames()` |
| `rve.previousMark()` | cherry_marks.py:137 | `MuSymbol("rvui.previousMarkedFrame")` 或手动遍历 |
| `rve.nextMark()` | cherry_marks.py:153 | `MuSymbol("rvui.nextMarkedFrame")` 或手动遍历 |
| `rve.deleteMarkAtFrame(f)` | cherry_marks.py:170 | `rvc.markFrame(f, False)` |
| `rve.clearMarks()` | cherry_marks.py:191 | 遍历 `markedFrames()` 逐个 `markFrame(f, False)` |

### 1.4 需要 MuSymbol 调用的函数(在 rvui 模块,未直接绑定到 rv.commands)

```python
from pymu import MuSymbol

# Wipe 工具开关(仅 RVStackGroup 视图下可用,rvui.mu:1895-1924)
MuSymbol("rvui.toggleWipe")()

# 标记导航(rvui.mu:2631, 2649)
MuSymbol("rvui.nextMarkedFrame")()
MuSymbol("rvui.previousMarkedFrame")()
```

---

## 2. cherry_marks.py 修复计划(258 行 → 重写存储层)

### 2.1 根因

`rv/extra_commands.py` 是 7 行空壳。所有 `rve.addMark` / `rve.marks` /
`rve.previousMark` / `rve.nextMark` / `rve.deleteMarkAtFrame` / `rve.clearMarks` 全部报
`AttributeError: module 'rv.extra_commands' has no attribute 'xxx'`。

### 2.2 OpenRV 2.0 标记 API 的限制

OpenRV 2.0 的标记是**纯帧号**,没有名称/备注字段:
- `markFrame(frame, True/False)` — 标记/取消标记
- `isMarked(frame)` — 查询
- `markedFrames()` — 返回 `int[]` 帧号列表

**cherry 的"标记名称"功能需自建 Python 字典存储**,可按会话存到 JSON 文件。
(README:97 也建议此方案)

### 2.3 代码骨架

```python
# -*- coding: utf-8 -*-
"""标记管理 (OpenRV 2.0) — 基于 markFrame/markedFrames + Python 字典存储名称"""

import csv, json, os
from cherry_utils import (
    get_save_file_dialog, get_open_file_dialog, input_text_dialog,
    show_info, show_warning, show_error
)

_MARKS_FILE = os.path.join(os.path.dirname(__file__), "cherry_marks.json")
_names = {}  # {frame: name}  内存缓存,启动时从 _MARKS_FILE 加载


def _get_rvc():
    try:
        from rv import commands as rvc
        return rvc
    except ImportError:
        show_error("无法连接 RV。")
        return None


def _load_names():
    """从 JSON 加载标记名称"""
    global _names
    try:
        if os.path.exists(_MARKS_FILE):
            with open(_MARKS_FILE, 'r', encoding='utf-8') as f:
                _names = {int(k): v for k, v in json.load(f).items()}
    except Exception:
        _names = {}


def _save_names():
    """保存标记名称到 JSON"""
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
        return [(f, _names.get(f, "Frame_{}".format(f))) for f in frames]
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
        rvc.markFrame(frame, True)        # ← OpenRV 2.0 正确 API
        _names[frame] = name
        _save_names()
        show_info("✅ 已在第 {} 帧添加标记：「{}」".format(frame, name))
    except Exception as e:
        show_error("添加标记失败:\n{}".format(e))


# ============ 查看标记 ============

def show_marks_dialog():
    """保留原 show_marks_dialog 的 PySide2 列表逻辑,数据源改用 get_all_marks()"""
    # ... 原 cherry_marks.py:80-119 的 QListWidget 逻辑不变,
    #     get_all_marks() 已改为基于 markedFrames(),双击跳转用 rvc.setFrame()
    pass  # 详见原代码 80-119 行,仅数据源已修正


# ============ 导航 ============

def jump_prev_mark():
    rvc = _get_rvc()
    if rvc is None:
        return
    try:
        # 方案 A:直接调 rvui 函数
        from pymu import MuSymbol
        MuSymbol("rvui.previousMarkedFrame")()
    except Exception:
        # 方案 B:手动遍历(回退)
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
        from pymu import MuSymbol
        MuSymbol("rvui.nextMarkedFrame")()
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
    if rvc.isMarked(f):
        rvc.markFrame(f, False)            # ← 取消标记
        _names.pop(f, None)
        _save_names()
        show_info("已删除第 {} 帧的标记。".format(f))
    else:
        show_warning("第 {} 帧没有标记。".format(f))


def clear_all_marks():
    rvc = _get_rvc()
    if rvc is None:
        return
    # 确认对话框逻辑保留(原 cherry_marks.py:180-189)
    try:
        for f in rvc.markedFrames():       # ← 遍历逐个清除 (rvui.mu:2566-2567 的模式)
            rvc.markFrame(int(f), False)
        _names.clear()
        _save_names()
        show_info("已清除所有标记。")
    except Exception as e:
        show_error("失败: {}".format(e))


# ============ 导出 / 导入 ============
# export_marks_csv / export_marks_json / import_marks_csv
# 数据源已改为 get_all_marks() (基于 markedFrames),其余逻辑不变。
# import_marks_csv 的 _add_mark 调用改为:
#   rvc.markFrame(frame, True); _names[frame] = name; _save_names()
```

### 2.4 注意事项

1. **名称存储**:OpenRV 标记无名称字段,`_names` 字典是纯 Python 侧的补充存储。
   保存到 `cherry_marks.json`(与 .py 同目录)。如该目录不可写,回退到 `show_error`。
2. **`show_marks_dialog`**:保留原 PySide2 QListWidget 逻辑(cherry_marks.py:80-119),
   只需把数据源改为 `get_all_marks()`,跳转改为 `rvc.setFrame(int(m.group()))`。
3. **`_add_mark` 辅助函数**:原代码有 `_add_mark(rvc, rve, frame, name)`,新版签名改为
   `_add_mark(rvc, frame, name)`,删去 `rve` 参数。`import_marks_csv` 调用处也要同步改。
4. **README:88 提到"跳转标记功能不需要"**:如用户确认,可删除 `jump_prev_mark`/`jump_next_mark`
   及菜单项。但建议保留(成本极低)。

---

## 3. cherry_export.py 修复计划(142 行 → 中等改动)

### 3.1 根因与状态

| 函数 | 根因 | 状态 |
|---|---|---|
| `export_current_frame` (line 33) | `rvc.writeFile(fp, frame)` 不存在 | 需改为 `exportCurrentFrame` |
| `export_all_marked_frames` (line 58) | 同上 | 同上 |
| `save_session_as` (line 78) | `rvc.saveSession(fp)` **其实存在!** | 可能已可用,需实测路径问题 |
| `package_session` (line 124-126) | `rvc.sourceNames()` 和 `rvc.sourceMediaPath()` 不存在 | 需改为 `sources()` + `sourceMedia()` |

### 3.2 exportCurrentFrame 签名(已确认)

来源:rvui.mu:4423-4436 的 `exportFrame` 包装器:
```
\: exportFrame (void; Event ev, (void;string) outputFunc)
{
    string f = saveFileDialog(false);
    outputFunc(f);    // ← exportCurrentFrame 接受一个文件名参数
}
```

`exportCurrentFrame` 的类型是 `(void; string)` — 接受文件路径,导出**当前帧**。
所以导出特定帧需先 `setFrame`。

### 3.3 sourceMedia 返回值(已确认)

来源:rvui.mu:5416 `sourceMedia(parts[1])._0`

`sourceMedia(node)` 返回一个元组/结构体,`._0`(Mu 语法)是媒体文件路径。
在 Python 中访问方式可能是 `result._0` 或 `result[0]` — **需实测确认**。

备选方案:`sourceMediaInfo(node, None)` 返回 dict,已知有 `width`/`height`/`startFrame`/`endFrame`
键(otio_reader.py:639, otio_writer.py:708),路径键名待确认(可能是 `fileName` 或 `path`)。

### 3.4 代码骨架

```python
# export_current_frame — 替换 writeFile
def export_current_frame():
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
        rvc.exportCurrentFrame(fp)         # ← 替换 rvc.writeFile(fp, frame)
        show_info("✅ 已导出第 {} 帧 →\n{}".format(frame, fp))
    except Exception as e:
        show_error("导出失败:\n{}".format(e))


# export_all_marked_frames — 批量导出
def export_all_marked_frames():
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
            rvc.setFrame(frame)             # ← 先跳到目标帧
            rvc.exportCurrentFrame(fname)   # ← 再导出
            ok += 1
        except Exception as e:
            fail.append((frame, str(e)))
    # 后续提示逻辑不变...


# package_session — 替换 sourceNames / sourceMediaPath
def package_session():
    rvc = _get_rvc()
    if rvc is None:
        return
    folder = get_folder_dialog("选择打包输出文件夹")
    if not folder:
        return
    # ... pkg_name 输入对话框逻辑不变 ...

    pkg_dir = os.path.join(folder, pkg_name)
    os.makedirs(pkg_dir, exist_ok=True)

    sp = os.path.join(pkg_dir, "session.rv")
    try:
        rvc.saveSession(sp)                 # ← 此函数存在,应可用
    except Exception as e:
        show_error("保存会话失败:\n{}".format(e))
        return

    media_dir = os.path.join(pkg_dir, "media")
    os.makedirs(media_dir, exist_ok=True)
    copied = 0
    try:
        for src in rvc.sources():           # ← 替换 sourceNames()
            try:
                # 方案 A:sourceMedia 取路径
                media_tuple = rvc.sourceMedia(src)
                mp = media_tuple._0 if hasattr(media_tuple, '_0') else media_tuple[0]
                # 方案 B(如方案 A 失败):sourceMediaInfo
                # info = rvc.sourceMediaInfo(src, None)
                # mp = info.get("fileName") or info.get("path")
                if mp and os.path.exists(mp):
                    dest = os.path.join(media_dir, os.path.basename(mp))
                    if not os.path.exists(dest):
                        shutil.copy2(mp, dest)
                        copied += 1
            except Exception:
                pass
    except Exception as e:
        print("[Cherry] 复制媒体出错: {}".format(e))
    # 后续提示逻辑不变...
```

### 3.5 注意事项

1. `save_session_as` 的 `rvc.saveSession(fp)` 存在于绑定表(rv_commands_setup.py:104),
   如仍失败,可能是文件路径权限或扩展名问题,需实测。
2. `exportCurrentFrame` 不支持指定帧号,必须先 `setFrame`。批量导出时会有画面跳转,
   可考虑 `rvc.stop()` 防止播放干扰。
3. `sourceMedia` 的 Python 返回值结构(是 tuple 还是对象)需实测。先试 `._0`,再试 `[0]`,
   都不行则回退 `sourceMediaInfo`。

---

## 4. cherry_smart_import.py + cherry_utils.py 修复计划

### 4.1 根因

- `rvc.addSource(filepath)` ✅ 存在(rv_commands_setup.py:179)
- `rvc.addSourceVerbose(path, start, end)` ✅ 存在(rv_commands_setup.py:182)
- **问题 1**:序列帧路径格式 `name.#.ext`(cherry_utils.py:46)可能不是 OpenRV 2.0 的格式
- **问题 2**:中文路径编码问题,报 `Open failed: No such file or directory`
- **问题 3**:`load_animation_and_reference` 中帧数识别错误(README:88)

### 4.2 待验证项(需实测)

#### 4.2.1 序列帧路径格式

cherry_utils.py:46 当前生成:
```python
'rv_source': os.path.join(directory, base + '.#.' + ext).replace('\\', '/')
```

OpenRV 可能的格式:
- `name.#.ext`(传统 RV 格式)— 可能仍支持
- `name.0001.ext`(展开为具体文件)— 一定能用但不优雅
- `name.%d.ext` + range

**验证方法**:打开 OpenRV → 用原生 File → Open 加载一个序列帧,观察状态栏显示的路径格式。
或查阅 `F:\Open RV 2.0\v2.0.0\PlugIns\Mu\extra_commands.mu` 中的 `sequenceOfFile` 实现。

#### 4.2.2 中文路径

Python 3 原生支持 Unicode 路径,问题可能在 Mu 层。尝试:
1. 直接传 Unicode 字符串(Python 3 默认)
2. 如失败,检查是否是 RV 的 Media Library 不支持 Unicode 路径(OpenRV 已知限制)

#### 4.2.3 addSourceVerbose 签名

cherry 代码:`rvc.addSourceVerbose(rv_src, first, last)`
Mu 签名可能是 `(void; string, int, int)` 或带更多参数。查 `extra_commands.mu` 或
`F:\Open RV 2.0\v2.0.0\PlugIns\Mu\` 下搜索 `addSourceVerbose`。

### 4.3 代码改动建议

```python
# cherry_utils.py — detect_sequence_from_file 的 rv_source 字段
# 如 # 格式不工作,改为返回目录 + 让 RV 自动检测:
'rv_source': os.path.join(directory, base + '.#.' + ext).replace('\\', '/')
# 备选:直接返回第一帧文件路径,让 addSource 自动识别序列
# 'rv_source': filepath.replace('\\', '/')

# cherry_smart_import.py — smart_import 的序列加载
# addSourceVerbose 如失败,回退到 addSource(单帧路径)让 RV 自动检测序列
try:
    rvc.addSourceVerbose(rv_src, first, last)
except Exception:
    try:
        rvc.addSource(rv_src)
    except Exception as e2:
        show_error("加载序列帧失败:\n{}".format(e2))
```

### 4.4 UI/UX 修复(README:89-90)

1. **`load_animation_and_reference` 的取消行为**(README:89):
   当前:第一步选文件 → 第二步选文件 → 如第二步取消,第一步已加载。
   期望:任意一步点 X/取消 → 整体取消,不加载任何文件。
   修复:在加载前检查两步都已完成,任一步 `None` 则直接 return。

   ```python
   def load_animation_and_reference():
       rvc = _get_rvc()
       if rvc is None:
           return
       anim = get_open_file_dialog("第 1 步:选择动画文件", "...")
       if not anim:
           return
       ref = get_open_file_dialog("第 2 步:选择参考视频", "...")
       if not ref:
           return  # ← 此时 anim 尚未加载,符合"整体取消"期望
       # 以下才执行加载...
   ```

   注意:原代码(79-101)确实在加载前检查了两步,所以**取消行为可能已正确**。
   需确认 `show_info` 提示框不会在取消时误触发加载。

2. **双视频帧数识别错误**(README:88):需实测,可能是 `sourceMediaInfo` 的
   `startFrame`/`endFrame` 返回值理解有误。

---

## 5. 验证清单

每个模块修复后,在 OpenRV 中实测以下场景:

### 5.1 cherry_marks.py
- [ ] 在某帧添加标记 → 检查 RV 时间线是否出现标记
- [ ] 添加标记时输入备注 → 关闭 RV 重启 → 备注是否从 JSON 恢复
- [ ] 查看标记列表 → 双击跳转
- [ ] 上一个/下一个标记导航
- [ ] 删除当前帧标记 → 时间线标记消失
- [ ] 清除全部标记
- [ ] 导出 CSV / JSON → 文件内容正确
- [ ] 从 CSV 导入 → 标记恢复

### 5.2 cherry_export.py
- [ ] 导出当前帧为 PNG → 文件生成且画面正确
- [ ] 添加 3 个标记 → 批量导出 → 3 个 PNG 生成
- [ ] 保存会话 → .rv 文件生成 → 重开 RV 加载正常
- [ ] 打包会话 → 目标文件夹有 session.rv + media/ 子目录

### 5.3 cherry_smart_import.py + cherry_utils.py
- [ ] 导入 MOV 文件 → 正常播放
- [ ] 导入中文路径文件 → 不报错
- [ ] 导入序列帧(选其中一帧) → 识别为序列,帧范围正确
- [ ] 一键加载动画+参考 → 两文件都加载,左右对比开启
- [ ] 一键加载时第一步取消 → 不加载任何文件
- [ ] 一键加载时第二步取消 → 不加载任何文件

### 5.4 cherry_compare.py(已修复,需回归验证)
- [ ] 加载 2 个源 → 左右并排 → 画面分两列
- [ ] 上下堆叠 → 画面上下排列
- [ ] 叠加 → 半透明叠加
- [ ] 差异高亮 → 差异区域高亮
- [ ] A/B 擦除 → 出现擦除手柄(F6 同效果)
- [ ] 退出对比 → 回到序列模式
- [ ] 不足 2 个源时点任意对比 → 提示"需要至少 2 个媒体源"

---

## 6. 通用修复注意事项

1. **每次修改源码后,必须同步到安装目录**:
   ```powershell
   Copy-Item "E:\RV Mod\Cherry_RV_Toolbox\cherry_xxx.py" `
             "F:\Open RV 2.0\v2.0.0\PlugIns\Python\cherry_xxx.py" -Force
   ```
   或删除 `__pycache__` 中的 `.pyc` 强制重新编译。

2. **清除 Python 缓存**:
   ```powershell
   Remove-Item "F:\Open RV 2.0\v2.0.0\PlugIns\Python\__pycache__\cherry_*.pyc" -Force -ErrorAction SilentlyContinue
   ```

3. **`setStringProperty` 签名**:第二参数必须是**列表** `["value"]`,不是字符串。
   第三参数 `True` 表示作为可撤销命令压栈。参考 ocio_source_setup.py:167。

4. **Mu 函数从 Python 调用**:`from pymu import MuSymbol; MuSymbol("模块.函数")()`。
   已验证可用的模块:`commands`、`extra_commands`、`rvui`、`runtime`。

5. **属性路径前缀**:
   - `#RVStack.composite.type` — `#` 表示"第一个该类型节点"
   - `defaultStack_stack.composite.type` — 直接指定节点名
   - 两者等价,`#` 形式更通用。

6. **`cherry_toolbox.py` 的 `_wrap` 函数**(line 15-19):包装无参函数接受 event 参数。
   新增菜单项时,回调必须用 `_wrap()` 包裹或自行接受 `event=None` 参数。

---

*本文档基于对 OpenRV 2.0 安装目录(`F:\Open RV 2.0\v2.0.0`)源码的完整研究生成。
所有 API 签名均标注了验证来源(文件名:行号)。执行修复时如遇与本文档描述不符的情况,
请以 OpenRV 实际源码为准并更新本文档。*
