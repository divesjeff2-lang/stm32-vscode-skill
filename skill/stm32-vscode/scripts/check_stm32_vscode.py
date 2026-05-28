#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET


COMMON_UV4_PATHS = [
    r"D:\keil5\UV4\UV4.exe",
    r"C:\Keil_v5\UV4\UV4.exe",
    r"C:\Keil\UV4\UV4.exe",
    r"C:\Program Files\Keil_v5\UV4\UV4.exe",
    r"C:\Program Files (x86)\Keil_v5\UV4\UV4.exe",
]


def find_uv4():
    env = os.environ.get("KEIL_UV4")
    if env and Path(env).exists():
        return Path(env)
    for candidate in COMMON_UV4_PATHS:
        path = Path(candidate)
        if path.exists():
            return path
    return None


def find_projects(workspace):
    ignored = {".pack", ".git", ".vscode", "node_modules"}
    projects = []
    for path in workspace.rglob("*.uvprojx"):
        if any(part in ignored for part in path.parts):
            continue
        projects.append(path)
    return sorted(projects)


def parse_targets(project):
    try:
        root = ET.parse(project).getroot()
    except ET.ParseError:
        return []
    targets = []
    for elem in root.findall(".//TargetName"):
        if elem.text and elem.text.strip():
            targets.append(elem.text.strip())
    return targets


def existing_header_dirs(workspace):
    preferred = [
        "app",
        "driver",
        "firmware/cmsis/core",
        "firmware/cmsis/device",
        "firmware/driver/inc",
        "Core/Inc",
        "Drivers/CMSIS/Include",
    ]
    found = []
    for rel in preferred:
        path = workspace / rel
        if path.exists():
            found.append(path)
    for pattern in [
        "driver/*",
        "Drivers/CMSIS/Device/ST/*/Include",
        "Drivers/STM32*xx_HAL_Driver/Inc",
    ]:
        for path in workspace.glob(pattern):
            if path.is_dir():
                found.append(path)
    return sorted(dict.fromkeys(found))


def read_cpp_config(workspace):
    path = workspace / ".vscode" / "c_cpp_properties.json"
    if not path.exists():
        return path, None, ["missing .vscode/c_cpp_properties.json"]
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        return path, None, [f"invalid c_cpp_properties.json: {exc}"]
    return path, data, []


def check_stale_include_paths(data):
    stale = []
    if not data:
        return stale
    for config in data.get("configurations", []):
        for item in config.get("includePath", []):
            if item in ("${default}",) or "${workspaceFolder}" in item or "*" in item:
                continue
            expanded = Path(os.path.expandvars(item))
            if not expanded.exists():
                stale.append(item)
    return stale


def make_cpp_properties(workspace, include_dirs):
    def rel_or_abs(path):
        try:
            return "${workspaceFolder}/" + path.relative_to(workspace).as_posix()
        except ValueError:
            return path.as_posix()

    includes = [rel_or_abs(path) for path in include_dirs]
    includes.append("${default}")
    return {
        "configurations": [
            {
                "name": "STM32-Keil",
                "includePath": includes,
                "defines": [
                    "USE_STDPERIPH_DRIVER",
                    "USE_HAL_DRIVER",
                    "STM32F40_41xxx",
                    "STM32F407xx",
                    "HSE_VALUE=8000000",
                    "__CC_ARM",
                    "__arm__",
                    "__weak=",
                    "__packed=",
                    "__inline=",
                    "__asm(x)=",
                    "__attribute__(x)=",
                ],
                "cStandard": "c99",
                "cppStandard": "c++17",
                "intelliSenseMode": "windows-gcc-arm",
            }
        ],
        "version": 4,
    }


def write_vscode(workspace, project, target, uv4, include_dirs):
    vscode = workspace / ".vscode"
    vscode.mkdir(exist_ok=True)
    cpp = make_cpp_properties(workspace, include_dirs)
    (vscode / "c_cpp_properties.json").write_text(
        json.dumps(cpp, indent=2), encoding="utf-8"
    )
    tasks = {
        "version": "2.0.0",
        "tasks": [
            {
                "label": "Keil: Build",
                "type": "shell",
                "command": str(uv4),
                "args": ["-b", str(project), "-t", target, "-o", str(project.parent / "build_vscode.log")],
                "group": {"kind": "build", "isDefault": True},
                "problemMatcher": [],
            },
            {
                "label": "Keil: Flash",
                "type": "shell",
                "command": str(uv4),
                "args": ["-f", str(project), "-t", target, "-o", str(project.parent / "flash_vscode.log")],
                "problemMatcher": [],
            },
        ],
    }
    (vscode / "tasks.json").write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def run_keil_build(project, target, uv4):
    log = project.parent / "skill_build_check.log"
    cmd = [str(uv4), "-b", str(project), "-t", target, "-o", str(log)]
    proc = subprocess.run(cmd, cwd=str(project.parent), text=True)
    text = log.read_text(errors="replace") if log.exists() else ""
    return proc.returncode, log, text


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", default=".", help="STM32 project/workspace root")
    parser.add_argument("--project", help="Specific .uvprojx path")
    parser.add_argument("--target", help="Keil target name")
    parser.add_argument("--write-vscode", action="store_true", help="write .vscode config")
    parser.add_argument("--build", action="store_true", help="run UV4 build check")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    if not workspace.exists():
        print(f"ERROR: workspace does not exist: {workspace}")
        return 2

    uv4 = find_uv4()
    print(f"workspace: {workspace}")
    print(f"uv4: {uv4 if uv4 else 'NOT FOUND'}")

    if args.project:
        projects = [Path(args.project).resolve()]
    else:
        projects = find_projects(workspace)
    print(f"uvprojx_count: {len(projects)}")
    for project in projects:
        print(f"  project: {project}")

    if not projects:
        print("ERROR: no .uvprojx found")
        return 1
    if len(projects) > 1 and not args.project:
        print("ERROR: multiple .uvprojx files found; rerun with --project")
        return 1

    project = projects[0]
    targets = parse_targets(project)
    print(f"targets: {', '.join(targets) if targets else 'NONE'}")
    target = args.target or (targets[0] if len(targets) == 1 else None)
    if not target:
        print("ERROR: target is ambiguous; rerun with --target")
        return 1

    header_dirs = existing_header_dirs(project.parent.parent if project.parent.name.lower() == "mdk" else workspace)
    if not header_dirs:
        header_dirs = existing_header_dirs(workspace)
    print("header_dirs:")
    for path in header_dirs:
        print(f"  {path}")

    cpp_path, cpp_data, cpp_errors = read_cpp_config(workspace)
    print(f"cpp_config: {cpp_path}")
    for error in cpp_errors:
        print(f"  WARN: {error}")
    stale = check_stale_include_paths(cpp_data)
    for item in stale[:20]:
        print(f"  STALE_INCLUDE: {item}")
    if len(stale) > 20:
        print(f"  STALE_INCLUDE: ... {len(stale) - 20} more")

    if args.write_vscode:
        if not uv4:
            print("ERROR: cannot write tasks.json without UV4.exe")
            return 1
        write_vscode(workspace, project, target, uv4, header_dirs)
        print("wrote .vscode/c_cpp_properties.json and .vscode/tasks.json")

    if args.build:
        if not uv4:
            print("ERROR: UV4.exe not found")
            return 1
        code, log, text = run_keil_build(project, target, uv4)
        print(f"build_exit_code: {code}")
        print(f"build_log: {log}")
        if text:
            print(text[-2000:])
        if "0 Error(s)" not in text:
            return 1

    return 0


if __name__ == "__main__":
    if platform.system() != "Windows":
        print("WARN: this checker is optimized for Windows Keil/VS Code setups")
    sys.exit(main())
