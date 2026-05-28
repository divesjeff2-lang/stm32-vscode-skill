# stm32-vscode-skill

English | [中文](#中文说明)

## Overview

stm32-vscode-skill is a Codex Skill for checking, configuring, and troubleshooting STM32 Keil MDK projects that are edited in VS Code and built or flashed through Keil uVision, EIDE, ST-Link, J-Link, or related tools.

It focuses on a common embedded workflow: keep Keil as the trusted build and flash backend, while using VS Code as the main editor for a cleaner, more efficient coding experience.

## Background

Keil uVision is reliable for STM32 build, debug, and flash workflows, but its editor experience can feel dated. Long coding sessions in Keil can be visually tiring, especially when reading large C files, switching between drivers, or tracking many header dependencies.

VS Code provides a more comfortable editing environment: better themes, fonts, navigation, search, extensions, split views, and task automation. The problem is that STM32 projects often fail in VS Code because IntelliSense include paths, Keil targets, device defines, and flash settings are not aligned.

This Skill turns those repeated setup and troubleshooting steps into a reusable workflow.

## Purpose

- Use VS Code for STM32 code editing.
- Keep Keil MDK/uVision as the build and flash backend.
- Quickly tell whether an error is a real Keil compile error or only a VS Code IntelliSense problem.
- Fix common red-squiggle issues such as missing `stm32f4xx.h`, undefined `USART_InitTypeDef`, or stale include paths.
- Check UV4 build and flash logs directly.
- Diagnose ST-Link and Flash Download failures with concrete evidence.

## What It Includes

- `skill/stm32-vscode/SKILL.md`: the Codex Skill instructions.
- `skill/stm32-vscode/scripts/check_stm32_vscode.py`: a local checker for Keil/VS Code STM32 projects.
- `skill/stm32-vscode/references/troubleshooting.md`: common symptoms and fixes.
- `dist/stm32-vscode.skill`: packaged Skill file.

## Typical Problems It Helps With

- VS Code shows many errors, but Keil builds successfully.
- `cannot open source input file "stm32f4xx.h"`.
- `USART_InitTypeDef`, `GPIO_InitTypeDef`, or `DMA_HandleTypeDef` is undefined.
- `.vscode/c_cpp_properties.json` points to an old project path.
- Multiple `.uvprojx` files exist and the wrong target is being used.
- Keil build succeeds but flash fails.
- ST-Link is detected by Windows but Keil reports `Internal DLL Error`.
- Flash log says `Flash Download failed - Target DLL has been cancelled`.

## Usage

Run the checker manually:

```powershell
python skill\stm32-vscode\scripts\check_stm32_vscode.py --workspace "E:\path\to\STM32Project"
```

If there are multiple Keil projects:

```powershell
python skill\stm32-vscode\scripts\check_stm32_vscode.py `
  --workspace "E:\path\to\workspace" `
  --project "E:\path\to\project\mdk\stm32f407.uvprojx"
```

Run a Keil build check:

```powershell
python skill\stm32-vscode\scripts\check_stm32_vscode.py `
  --workspace "E:\path\to\workspace" `
  --project "E:\path\to\project\mdk\stm32f407.uvprojx" `
  --build
```

Generate VS Code config files only when you intentionally want the script to write `.vscode` files:

```powershell
python skill\stm32-vscode\scripts\check_stm32_vscode.py `
  --workspace "E:\path\to\workspace" `
  --project "E:\path\to\project\mdk\stm32f407.uvprojx" `
  --write-vscode
```

## Requirements

- Windows
- Python 3
- Keil MDK/uVision installed
- A valid STM32 Keil project, usually with `.uvprojx` and `.uvoptx`
- ST-Link/J-Link/CMSIS-DAP hardware for flashing

Common Keil path examples:

```text
D:\keil5\UV4\UV4.exe
C:\Keil_v5\UV4\UV4.exe
C:\Keil\UV4\UV4.exe
```

## Notes

Successful flashing proves that the image was downloaded and verified. It does not by itself prove that the application logic is correct. Use LED behavior, serial output, debugger state, or peripheral measurements to confirm runtime behavior.

---

# 中文说明

## 简介

stm32-vscode-skill 是一个 Codex Skill，用来检查、配置和排查 STM32 Keil MDK 工程在 VS Code 中进行代码编写、编译和烧录时遇到的问题。它适用于 Keil uVision、EIDE、ST-Link、J-Link 等常见 STM32 开发流程。

它的核心思路是：**用 VS Code 写代码，用 Keil 作为可靠的编译和烧录后端**。

## 背景

Keil uVision 在 STM32 的编译、调试、烧录方面很稳定，但编辑器界面相对老旧。长时间看代码时，尤其是看大型 C 文件、驱动文件、头文件依赖时，容易眼睛疲劳，代码导航和搜索体验也不如 VS Code 舒服。

VS Code 的主题、字体、跳转、搜索、分屏、插件和任务系统更适合长时间写代码。但很多 STM32 工程直接放进 VS Code 后，会出现一堆红线，例如头文件找不到、结构体未定义、宏未定义等。这些问题很多并不是代码真的错了，而是 VS Code 的 include path、芯片宏、Keil target 或烧录配置没有对齐。

这个 Skill 就是把这些重复的检查和修复流程整理成可复用工具。

## 目的

- 使用 VS Code 进行 STM32 代码编写，提高阅读和编辑效率。
- 保留 Keil MDK/uVision 作为编译和烧录后端，降低迁移成本。
- 快速判断问题是真实编译错误，还是 VS Code IntelliSense 误报。
- 修复常见红线问题，例如 `stm32f4xx.h` 找不到、`USART_InitTypeDef` 未定义、include path 指向旧目录。
- 直接读取 Keil `UV4.exe` 构建和烧录日志。
- 根据日志判断 ST-Link、Flash Download、芯片连接等问题。

## 包含内容

- `skill/stm32-vscode/SKILL.md`：Codex Skill 主说明。
- `skill/stm32-vscode/scripts/check_stm32_vscode.py`：STM32 Keil/VS Code 工程检查脚本。
- `skill/stm32-vscode/references/troubleshooting.md`：常见故障和处理方式。
- `dist/stm32-vscode.skill`：打包后的 Skill 文件。

## 适合解决的问题

- VS Code 一堆红线，但 Keil 可以正常编译。
- `cannot open source input file "stm32f4xx.h"`。
- `USART_InitTypeDef`、`GPIO_InitTypeDef`、`DMA_HandleTypeDef` 未定义。
- `.vscode/c_cpp_properties.json` 里还指向旧工程路径。
- 工程里有多个 `.uvprojx`，VS Code 或 EIDE 选错 target。
- Keil 编译成功，但烧录失败。
- Windows 能识别 ST-Link，但 Keil 报 `Internal DLL Error`。
- 烧录日志出现 `Flash Download failed - Target DLL has been cancelled`。

## 使用方法

手动检查工程：

```powershell
python skill\stm32-vscode\scripts\check_stm32_vscode.py --workspace "E:\你的STM32工程路径"
```

如果工作区里有多个 Keil 工程：

```powershell
python skill\stm32-vscode\scripts\check_stm32_vscode.py `
  --workspace "E:\你的工作区路径" `
  --project "E:\你的工程路径\mdk\stm32f407.uvprojx"
```

检查 Keil 是否能真实编译：

```powershell
python skill\stm32-vscode\scripts\check_stm32_vscode.py `
  --workspace "E:\你的工作区路径" `
  --project "E:\你的工程路径\mdk\stm32f407.uvprojx" `
  --build
```

只有在你确实想让脚本生成或覆盖 `.vscode` 配置时，再使用：

```powershell
python skill\stm32-vscode\scripts\check_stm32_vscode.py `
  --workspace "E:\你的工作区路径" `
  --project "E:\你的工程路径\mdk\stm32f407.uvprojx" `
  --write-vscode
```

## 环境要求

- Windows
- Python 3
- 已安装 Keil MDK/uVision
- 有正常的 STM32 Keil 工程，通常包含 `.uvprojx` 和 `.uvoptx`
- 如果需要烧录，需要 ST-Link、J-Link 或 CMSIS-DAP 等调试器

## 补充说明

烧录成功只说明程序已经下载并校验通过，不等于业务逻辑一定运行正确。实际运行还需要通过 LED、串口输出、调试器状态、外设波形或传感器数据继续确认。
