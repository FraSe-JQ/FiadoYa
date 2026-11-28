"""Usa el rasterizador canónico del skill, con Word nativo como conversor en Windows.
No se utiliza LibreOffice de escritorio. Solo se abre el entregable generado.
"""
from pathlib import Path
import importlib.util,subprocess,os,sys

ROOT=Path(__file__).resolve().parents[2]
DEP=Path(sys.executable).parents[1]
if DEP.name=='python':DEP=DEP.parent
elif DEP.name=='dependencies':pass
else:DEP=Path(sys.executable).parent.parent
# Windows bundled python lives at dependencies/python/python.exe.
DEP=Path(sys.executable).parent.parent
for candidate in [DEP/'native/poppler/Library/bin',DEP/'native/poppler/bin',DEP/'bin/override']:
    os.environ['PATH']=str(candidate)+os.pathsep+os.environ.get('PATH','')
skill=Path('C:/Users/Asus/.codex/plugins/cache/openai-primary-runtime/documents/26.1123.11515/skills/documents/render_docx.py')
spec=importlib.util.spec_from_file_location('canonical_render_docx',skill);renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)
def convert_with_word(doc_path,user_profile,convert_tmp_dir,stem,verbose):
    target=Path(convert_tmp_dir)/(stem+'.pdf')
    powershell=DEP/'native/powershell/pwsh.exe'
    result=subprocess.run([str(powershell),'-NoProfile','-File',str(ROOT/'scripts/informe/export-word-pdf.ps1'),'-InputFile',str(Path(doc_path).resolve()),'-OutputFile',str(target)],capture_output=True,text=True,encoding='utf-8',errors='replace')
    log=result.stdout+'\n'+result.stderr
    if verbose:print(log)
    if result.returncode or not target.exists():raise RuntimeError('La exportación nativa de Word falló: '+log)
    return str(target),log
renderer.convert_to_pdf=convert_with_word
renderer.main()
