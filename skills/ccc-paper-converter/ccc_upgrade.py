from pathlib import Path
import subprocess,sys
base=Path(__file__).resolve().parent
python=Path(r'C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\python.exe')
tool=base/'ccc_converter_tool.py'
args=sys.argv[1:]
if not args:
 print('Usage: python ccc_upgrade.py convert -i PDF_DIR -o MD_DIR');sys.exit(2)
if args[0] in ('convert','pipeline') and '--engine' not in args:
 args+=['--engine','docling']
sys.exit(subprocess.call([str(python),str(tool),*args]))
