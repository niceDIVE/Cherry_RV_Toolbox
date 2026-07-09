# 🍒 Cherry RV 工具箱 v1.0

> 动画师专用的 OpenRV 导入导出工具集
>
> 作者: **7FB** ｜ 借助 AI 辅助制作
>
> 许可证: **GPL-3.0**

---

## ⚠️ 防骗声明

> **本项目完全免费开源,永不出售。**
>
> 如果你花钱买到了这个工具,说明你被二道贩子骗了 — 请立即要求退款。
>
> 正版获取地址:本 GitHub 仓库 → Releases → 下载 `Cherry_RV_Toolbox-1.0.rvpkg`
>
> 依据 GPL-3.0 协议,任何人都可以自由使用、修改、分发本项目,但**必须保持开源、必须附带源码、不得闭源转卖**。

---

## 简介

Cherry RV 工具箱是一组面向三维动画师的 OpenRV 2.0 插件,在菜单栏创建「🎬 Cherry工具箱」,提供智能导入、多模式对比、标记管理、批量导出、会话打包、自定义热键等功能。

专为动画师日常工作流设计:导入动画与参考、逐帧对比、标记关键帧、批量导出截图。

## 功能一览

| 功能 | 说明 |
|---|---|
| 📥 智能导入 | 自动识别 MOV/MP4/AVI/序列帧,选任意一帧即可导入整条序列 |
| 📥 一键加载动画+参考 | 依次选择两个文件,自动加载并开启左右对比 |
| 🔍 对比模式 | 左右并排 / 上下堆叠 / 叠加(加法混合) / 差异高亮 / A/B 擦除 / 退出对比 |
| 🏷️ 标记管理 | 添加(带备注) / 查看 / 上一个 / 下一个 / 删除 / 清除 / 导入导出 CSV·JSON |
| 🖼️ 导出截图 | 当前帧导出为 PNG/JPG/EXR/TIFF;批量导出所有标记帧 |
| 💾 会话管理 | 保存 .rv 会话;打包会话+媒体到文件夹供分享 |
| ⌨️ 自定义热键 | 菜单内可视化设置,支持字母/数字/F键/方向键 + Ctrl/Shift/Alt |

## 系统要求

- **OpenRV 2.0** 及以上版本(需自行安装,本项目不含 OpenRV 本体)

## 安装

### 方式一:命令行(推荐)

```bash
rvpkg -force -install -add "<OpenRV安装路径>\PlugIns" "Cherry_RV_Toolbox-1.0.rvpkg"
```

示例(假设 OpenRV 装在 `C:\Program Files\Open RV 2.0\v2.0.0`):

```bash
rvpkg -force -install -add "C:\Program Files\Open RV 2.0\v2.0.0\PlugIns" "Cherry_RV_Toolbox-1.0.rvpkg"
```

安装后重启 OpenRV 即可。

### 方式二:GUI

1. 打开 OpenRV
2. 菜单 → **Preferences** → **Packages**
3. 点 **Add** → 选择 `Cherry_RV_Toolbox-1.0.rvpkg`
4. 勾选 **Install** + **Load**
5. 重启 OpenRV

安装成功后,菜单栏会出现「🎬 Cherry工具箱」。

## 默认热键

可通过菜单「⌨️ 设置热键…」自定义,保存后重启生效。

| 热键 | 功能 |
|---|---|
| **J** | 添加标记(带备注) |
| **K** | 查看标记列表 |
| **Ctrl+Shift+I** | 智能导入 |
| **Ctrl+Shift+E** | 导出当前帧 |
| **Ctrl+Shift+1** | 左右并排 |
| **Ctrl+Shift+2** | 上下堆叠 |
| **Ctrl+Shift+0** | 退出对比 |

> RV 原生热键 **Alt+←/→** 可在标记间跳转,**F6** 可切换 Wipe 工具。

## 快速上手

1. **导入视频**:菜单「智能导入」或 Ctrl+Shift+I → 选择视频文件
2. **对比两个视频**:菜单「一键加载动画+参考」→ 依次选两个文件 → 自动左右对比
3. **切换对比模式**:菜单「对比模式」→ 选左右/上下/叠加/差异/擦除
4. **加标记**:播放到需要的帧 → 按 J → 输入备注
5. **导出标记帧**:菜单「批量导出所有标记帧」→ 选文件夹 → 自动导出全部

## 配置文件

| 文件 | 位置 | 用途 |
|---|---|---|
| `.cherry_rv_hotkeys.json` | 用户主目录 (`~`) | 自定义热键配置 |
| `.cherry_rv_marks.json` | 用户主目录 (`~`) | 标记备注名称 |

删除这些文件可恢复默认设置。

## 项目结构

```
Cherry_RV_Toolbox/
├── PACKAGE                  ← RV 包清单(YAML)
├── cherry_toolbox.py        ← MinorMode 入口 + 菜单
├── cherry_utils.py          ← 序列检测、对话框、消息
├── cherry_smart_import.py   ← 智能导入
├── cherry_compare.py        ← 对比模式切换
├── cherry_marks.py          ← 标记管理
├── cherry_export.py         ← 导出/打包
├── cherry_hotkeys.py        ← 自定义热键系统
├── REPAIR_PLAN.md           ← 开发文档(API 研究笔记)
├── LICENSE                  ← GPL-3.0
└── README.md                ← 本文件
```

## 技术信息

- 平台: OpenRV 2.0(Python 3.10 + MinorMode 架构)
- 依赖: PySide2(OpenRV 自带)
- 语言: Python 3
- 包格式: .rvpkg(zip)

## 许可证

本项目基于 [GPL-3.0](LICENSE) 协议开源。

- ✅ 自由使用、修改、分发
- ✅ 个人和商业项目均可使用
- ❌ 闭源转卖
- ❌ 去除版权声明后分发

## 致谢

- [OpenRV](https://github.com/AcademySoftwareFoundation/OpenRV) — ASWF 开源项目
- 本工具箱的 API 研究基于 OpenRV 2.0 安装目录中的 `rv_commands_setup.py`、`rvui.mu` 等源码

---

*作者: 7FB ｜ 借助 AI 辅助制作 ｜ GPL-3.0*
