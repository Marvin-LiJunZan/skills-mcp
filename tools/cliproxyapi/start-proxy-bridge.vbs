' ResearchOS AI Relay - login autostart entry
' Launched by explorer.exe at logon, so the guardian and every service it spawns
' live OUTSIDE the WorkBuddy process tree / Job Object.
' Closing WorkBuddy therefore no longer kills the model relay.
'
' The guardian owns: Magpie gateway (23425), Local Router (8300), Web panel (3426),
' Proxy Bridge (17890). It self-heals and injects MAGPIE_WEB_KEY.
Option Explicit
Dim sh, root, pyw, guardian, cmd
root = "C:\JunzanLi_project\skills_mcp"
pyw = root & "\python\miniconda3\pythonw.exe"
guardian = root & "\tools\cliproxyapi\relay_guardian.py"
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = root
cmd = """" & pyw & """ """ & guardian & """ --detached"
sh.Run cmd, 0, False
