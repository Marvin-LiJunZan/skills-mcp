# -*- coding: utf-8 -*-
"""Safe-ish Office preview conversion using installed Windows Office, isolated subprocess."""
import sys
from pathlib import Path
import pythoncom
import win32com.client

def main(src, dst):
    src, dst = Path(src).resolve(), Path(dst).resolve()
    if not src.is_file(): raise FileNotFoundError(src)
    if src.suffix.lower() not in {".doc",".docx",".ppt",".pptx",".xls",".xlsx"}:
        raise ValueError("Unsupported Office type")
    dst.parent.mkdir(parents=True,exist_ok=True)
    pythoncom.CoInitialize()
    app,doc=None,None
    try:
        ext=src.suffix.lower()
        if ext in {".doc",".docx"}:
            app=win32com.client.DispatchEx("Word.Application")
            app.Visible=False
            app.DisplayAlerts=0
            app.AutomationSecurity=3
            app.Options.UpdateLinksAtOpen=False
            doc=app.Documents.Open(str(src),ConfirmConversions=False,ReadOnly=True,AddToRecentFiles=False,OpenAndRepair=True)
            doc.ExportAsFixedFormat(OutputFileName=str(dst),ExportFormat=17,OpenAfterExport=False)
        elif ext in {".ppt",".pptx"}:
            app=win32com.client.DispatchEx("PowerPoint.Application")
            app.AutomationSecurity=3
            doc=app.Presentations.Open(str(src),ReadOnly=True,Untitled=False,WithWindow=False)
            # ppSaveAsPDF=32 avoids COM PrintRange optional-argument conversion errors.
            doc.SaveAs(str(dst),32)
        else:
            app=win32com.client.DispatchEx("Excel.Application")
            app.Visible=False
            app.DisplayAlerts=False
            app.AskToUpdateLinks=False
            app.AutomationSecurity=3
            doc=app.Workbooks.Open(str(src),UpdateLinks=0,ReadOnly=True,IgnoreReadOnlyRecommended=True)
            doc.ExportAsFixedFormat(0,str(dst),Quality=0,IncludeDocProperties=False,IgnorePrintAreas=False,OpenAfterPublish=False)
        if not dst.is_file() or dst.stat().st_size<100:
            raise RuntimeError("No PDF output produced")
        print(str(dst))
    finally:
        try:
            if doc is not None:doc.Close(False)
        except Exception:pass
        try:
            if app is not None:app.Quit()
        except Exception:pass
        pythoncom.CoUninitialize()

if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("usage: office_render.py input output.pdf")
    main(sys.argv[1],sys.argv[2])
