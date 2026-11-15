' ResearchOS AI Relay - silent launcher
' Starts the standalone guardian WITHOUT any console window.
' Launched by explorer.exe (login) so it never belongs to the WorkBuddy process tree.
Option Explicit
Dim sh, root, pyw, script, cmd
root = "C:\JunzanLi_project\skills_mcp"
pyw = root & "\python\miniconda3\pythonw.exe"
script = root & "\tools\cliproxyapi\relay_guardian.py"
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = root
cmd = """" & pyw & """ """ & script & """ --detached"
sh.Run cmd, 0, False
