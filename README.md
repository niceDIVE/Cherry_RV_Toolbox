# 🍒 Cherry RV 工具箱

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0-red.svg)](release/Cherry_RV_Toolbox-1.0.rvpkg)
[![Platform](https://img.shields.io/badge/OpenRV-2.0+-green.svg)](https://github.com/AcademySoftwareFoundation/OpenRV)
[![Python](https://img.shields.io/badge/Python-3.10+-yellow.svg)](https://www.python.org)

> 动画师专用的 OpenRV 导入导出工具集
>
> 作者: **7FB** ｜ 借助 AI 辅助制作 ｜ GPL-3.0

---

## ⚠️ 防骗声明

> **本项目完全免费开源,永不出售。**
>
> 如果你花钱买到了这个工具,你被二道贩子骗了 — 请立即退款。
>
> 正版下载:本仓库 [Releases](../../releases) → `Cherry_RV_Toolbox-1.0.rvpkg`
>
> GPL-3.0 协议:可自由使用、修改、分发,但**必须开源、必须附带源码、不得闭源转卖**。

---

## 功能

| 功能 | 说明 |
|---|---|
| 📥 智能导入 | 自动识别 MOV/MP4/AVI/序列帧,选一帧即导入整条序列 |
| 📥 一键动画+参考 | 选两个文件 → 自动加载 + 左右对比 |
| 👥 左右并排 | Tile 行布局,两视频并排 |
| 📐 上下堆叠 | Tile 列布局,两视频上下 |
| 🔳 叠加 | 加法混合,两视频叠加可见 |
| 🔴 差异高亮 | 像素差异对比 |
| ↔️ A/B 擦除 | 交互式 wipe 手柄,滑动对比 |
| 🏷️ 标记管理 | 增删查改 + CSV/JSON 导入导出(备注存本地 JSON) |
| 🖼️ 截图导出 | 当前帧 → PNG/JPG/EXR/TIFF;批量导出所有标记帧 |
| 💾 会话打包 | 保存 .rv + 媒体文件到文件夹,直接发同事 |
| ⌨️ 自定义热键 | 可视化设置,支持字母/数字/F键/方向键 + Ctrl/Shift/Alt |

## 下载与安装

### 下载

从 [Releases](../../releases) 页面下载 `Cherry_RV_Toolbox-1.0.rvpkg`(13KB)。

<details>
<summary>📦 安装步骤(点击展开)</summary>

**方式一:命令行**

```bash
rvpkg -force -install -add "<OpenRV路径>\PlugIns" "Cherry_RV_Toolbox-1.0.rvpkg"
```

**方式二:GUI**

1. 打开 OpenRV → Preferences → Packages
2. Add → 选 `Cherry_RV_Toolbox-1.0.rvpkg`
3. 勾 Install + Load → 重启

</details>

> 要求:OpenRV 2.0+(需自行安装,本插件不含 OpenRV 本体)

## 默认热键

| 键 | 功能 | | 键 | 功能 |
|---|---|---|---|---|
| **J** | 添加标记 | | **Ctrl+Shift+I** | 智能导入 |
| **K** | 查看标记 | | **Ctrl+Shift+E** | 导出当前帧 |
| **Ctrl+Shift+1** | 左右并排 | | **Ctrl+Shift+2** | 上下堆叠 |
| **Ctrl+Shift+0** | 退出对比 | | | |

菜单「⌨️ 设置热键…」可自定义全部快捷键。RV 原生 **Alt+←/→** 跳转标记,**F6** 切换 Wipe。

## 快速上手

1. **导入**:Ctrl+Shift+I → 选视频文件
2. **对比**:菜单「一键加载动画+参考」→ 选两个文件 → 自动左右对比
3. **标记**:播放到关键帧 → 按 J → 输入备注
4. **导出**:菜单「批量导出所有标记帧」→ 选文件夹 → 全部导出

## 配置文件

| 文件 | 位置 | 用途 |
|---|---|---|
| `.cherry_rv_hotkeys.json` | `~` (用户主目录) | 自定义热键 |
| `.cherry_rv_marks.json` | `~` (用户主目录) | 标记备注名称 |

删掉即恢复默认。

## 项目结构

```
├── cherry_toolbox.py        ← 入口 + 菜单
├── cherry_utils.py          ← 序列检测、对话框
├── cherry_smart_import.py   ← 智能导入
├── cherry_compare.py        ← 对比模式
├── cherry_marks.py          ← 标记管理
├── cherry_export.py         ← 导出/打包
├── cherry_hotkeys.py        ← 自定义热键
├── PACKAGE                  ← RV 包清单
└── release/
    ├── Cherry_RV_Toolbox-1.0.rvpkg   ← 也可从 Releases 下载
    └── INSTALL.md                    ← 安装教程
```

## 许可证

[GPL-3.0](LICENSE) — 自由使用、修改、分发;禁止闭源转卖。

---

*作者: 7FB ｜ 借助 AI 辅助制作 ｜ GPL-3.0*
