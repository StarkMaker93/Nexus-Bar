# RYGER NEXUS PANEL — Copyright (C) 2026 Starkmaker (RYGER-93) — SPDX-License-Identifier: GPL-3.0-only
"""Crea version_info.txt (proprietà del file .exe in Windows) a partire dal file VERSION."""
import re

ver = open("VERSION", encoding="utf-8").read().strip()
nums = (re.findall(r"\d+", ver) + ["0", "0", "0", "0"])[:4]
tup = ", ".join(nums)
txt = f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers=({tup}), prodvers=({tup}), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('CompanyName', 'Starkmaker (RYGER-93)'),
      StringStruct('FileDescription', 'RYGER NEXUS PANEL'),
      StringStruct('FileVersion', '{ver}'),
      StringStruct('InternalName', 'RYGER-NEXUS-PANEL'),
      StringStruct('LegalCopyright', 'Copyright (C) 2026 Starkmaker (RYGER-93). GPL-3.0-only. Nessuna garanzia.'),
      StringStruct('OriginalFilename', 'RYGER-NEXUS-PANEL.exe'),
      StringStruct('ProductName', 'RYGER NEXUS PANEL'),
      StringStruct('ProductVersion', '{ver}')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])])
"""
open("version_info.txt", "w", encoding="utf-8").write(txt)
print("version_info.txt creato per", ver)
