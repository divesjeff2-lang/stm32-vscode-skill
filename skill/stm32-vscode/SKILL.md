---
name: stm32-vscode
description: Check, configure, and troubleshoot STM32 Keil MDK/uVision projects used from VS Code, including EIDE or tasks.json workflows, C/C++ IntelliSense include paths, AC5/ARMCC builds, UV4.exe build/flash commands, ST-Link download failures, flash logs, and common errors such as missing stm32f4xx.h or undefined USART_InitTypeDef.
---

# STM32 VS Code

Use this skill when helping with STM32 projects that are edited in VS Code but built or flashed through Keil MDK/uVision, EIDE, ST-Link, J-Link, or related command-line tools.

## Workflow

1. Establish whether the problem is editor-only or build/flash-real:
   - Editor-only: VS Code red squiggles, missing headers in Problems panel, symbols undefined in IntelliSense.
   - Build-real: Keil build log has nonzero errors or no output artifact.
   - Flash-real: build succeeds but UV4 `-f`, EIDE download, ST-Link, or target connection fails.

2. Locate the actual project root:
   - Prefer the directory containing `.uvprojx`, `.uvoptx`, `.eide`, `.vscode`, `app`, `driver`, `firmware`, `Core`, or `Drivers`.
   - Verify paths exactly. Pay attention to misspellings, spaces, commas, Chinese punctuation, and copied paths from screenshots.
   - If multiple `.uvprojx` files exist, ask the user which lesson/module/project is active or infer from open files.

3. Run the checker if local files are available:

```powershell
python C:\Users\dives\.codex\skills\stm32-vscode\scripts\check_stm32_vscode.py --workspace "<project-root>"
```

Use `--project "<path-to.uvprojx>"` if more than one Keil project is found.
Use `--write-vscode` only after deciding it is appropriate to create/update `.vscode/c_cpp_properties.json` and `.vscode/tasks.json`.

4. Verify real build before editing code:

```powershell
& "<UV4.exe>" -b "<project.uvprojx>" -t "<target>" -o "<build.log>"
```

For a full check:

```powershell
& "<UV4.exe>" -r "<project.uvprojx>" -t "<target>" -o "<rebuild.log>"
```

Treat `0 Error(s), 0 Warning(s)` and a fresh `.axf`, `.hex`, or `.bin` as evidence that source compilation is OK.

5. Verify flash separately:

```powershell
& "<UV4.exe>" -f "<project.uvprojx>" -t "<target>" -o "<flash.log>"
```

Treat `Erase Done`, `Programming Done`, and `Verify OK` as flash success.

## Fix Strategy

For VS Code red squiggles with successful Keil build:

- Fix `.vscode/c_cpp_properties.json`, not the C source.
- Remove stale absolute paths that point to old folders.
- Add include roots for the current project, commonly:
  - `app`
  - `driver` and its subdirectories
  - `firmware/cmsis/core`
  - `firmware/cmsis/device`
  - `firmware/driver/inc`
  - `Core/Inc`
  - `Drivers/CMSIS/Include`
  - `Drivers/CMSIS/Device/ST/<family>/Include`
  - `Drivers/STM32<family>xx_HAL_Driver/Inc`
- Add defines that match the Keil target, commonly `USE_STDPERIPH_DRIVER`, `USE_HAL_DRIVER`, `STM32F40_41xxx`, `STM32F407xx`, or the exact CubeMX chip define.
- Reset IntelliSense after config changes: `C/C++: Reset IntelliSense Database`.

For Keil build failures:

- Read the Keil log first; do not rely on VS Code Problems alone.
- Check target name, toolchain AC5/AC6 selection, include paths, startup file, scatter file, and missing source files.
- For StdPeriph projects, verify `stm32f4xx_conf.h` includes the needed peripheral headers.

For flash failures:

- Confirm the board is physically connected and powered before changing project files.
- Check Windows detects ST-Link/J-Link/CMSIS-DAP.
- Check Keil Options for Target:
  - Debug adapter selected correctly.
  - Flash Download algorithm matches chip flash size and address.
  - Reset mode/SWD speed are reasonable.
- `Internal DLL Error` or `Flash Download failed - Target DLL has been cancelled` often means no target connection, stale ST-Link firmware/driver, wrong debug adapter setting, or a board reset/boot wiring issue.

## Output Expectations

When responding to the user:

- State whether build passed, flash passed, and whether remaining errors are editor diagnostics.
- Quote the decisive log lines, especially `0 Error(s)`, `Programming Done`, `Verify OK`, or the first real compiler error.
- Provide exact file paths changed.
- Keep fixes scoped to `.vscode`, `.eide`, Keil project options, or source files as indicated by the evidence.
- Do not claim "runtime success" from flashing alone; flashing proves download, not application behavior. Say that application behavior still needs serial output, LED, debugger, or peripheral observation when relevant.

## References

Read `references/troubleshooting.md` when diagnosing common STM32/Keil/VS Code symptoms or mapping log text to likely causes.
