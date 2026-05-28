# STM32 Keil VS Code Troubleshooting

## Symptom Map

`cannot open source input file "stm32f4xx.h"` in VS Code Problems:

- Usually IntelliSense include path is wrong.
- If Keil build succeeds, do not edit code first.
- Add the project's CMSIS device include directory, such as `firmware/cmsis/device` or `Drivers/CMSIS/Device/ST/STM32F4xx/Include`.

`USART_InitTypeDef`, `GPIO_InitTypeDef`, `DMA_HandleTypeDef` undefined:

- For StdPeriph projects, the peripheral driver include directory is missing or `USE_STDPERIPH_DRIVER` / chip family define is missing.
- For HAL projects, HAL include paths or `USE_HAL_DRIVER` / exact chip define are missing.
- If a HAL symbol appears in a StdPeriph project, check whether VS Code is resolving the wrong header tree.

Keil build succeeds but VS Code shows many red squiggles:

- Treat as editor configuration.
- Inspect `.vscode/c_cpp_properties.json` for stale absolute paths.
- Use `${workspaceFolder}` where possible.
- Reset IntelliSense database after changes.

Keil build fails:

- Read the `.log` or `Objects/*.build_log.htm`.
- Check the first compiler error, not the last cascade.
- Confirm target name from `.uvprojx`.
- Confirm include paths in Keil project options, startup file, linker scatter file, and required driver source files.

Flash log says `Internal DLL Error`:

- Check board is inserted and powered.
- Confirm ST-Link is present in Windows Device Manager.
- Try lower SWD clock in Keil Debug Settings.
- Update ST-Link firmware using Keil's `ST-LinkUpgrade.exe` or STM32CubeProgrammer if available.
- Check BOOT0, NRST, SWDIO, SWCLK, GND, and 3V3 wiring.

Flash log says `Flash Download failed - Target DLL has been cancelled`:

- Often the adapter is present but the MCU target is not reachable.
- Verify debug adapter selection and flash algorithm.
- For STM32F407VETx, a common internal flash algorithm is `STM32F4xx_512.FLM` at `0x08000000`.

Flash log says `Erase Done. Programming Done. Verify OK.`:

- Flash succeeded.
- If the program "does not run", inspect reset behavior, clock config, vector table, boot pins, watchdog, and application-level evidence such as serial output or LED state.

## Useful Windows Checks

Check detected debug probes:

```powershell
Get-PnpDevice -PresentOnly | Where-Object {
  $_.FriendlyName -match 'ST-Link|STLINK|STM32|J-Link|CMSIS|DAP' -or
  $_.InstanceId -match 'VID_0483|VID_1366|VID_0D28'
}
```

Common Keil paths:

```text
D:\keil5\UV4\UV4.exe
C:\Keil_v5\UV4\UV4.exe
C:\Keil\UV4\UV4.exe
```

Common generated outputs:

```text
mdk\Objects\<target>.axf
mdk\Objects\<target>.hex
mdk\Listings\<target>.map
mdk\Objects\<target>.build_log.htm
```
