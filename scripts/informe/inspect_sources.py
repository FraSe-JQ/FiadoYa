from pathlib import Path
import json, hashlib, re, subprocess, collections, os
from docx import Document
from docx.shared import Cm
import pdfplumber, openpyxl

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'.local/informe-qa';OUT.mkdir(parents=True,exist_ok=True)
manifest=[]
for base in ['frontend/src','backend/src','docs','infrastructure']:
    for file in sorted((ROOT/base).rglob('*')):
        if file.suffix in ['.java','.ts','.html','.css','.yml','.json','.sql','.md','.mmd'] and 'referencias-extraidas' not in str(file):
            content=file.read_text(encoding='utf-8-sig',errors='replace')
            manifest.append({'file':file.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'lines':len(content.splitlines())})
for file in list((ROOT/'reference').glob('*.xlsx')):
    book=openpyxl.load_workbook(file,data_only=True)
    text='\n'.join(sheet.title+'\n'+'\n'.join(' | '.join(str(cell) for cell in row if cell is not None) for row in sheet.values) for sheet in book)
    (OUT/(file.stem+'.txt')).write_text(text,encoding='utf-8')
with pdfplumber.open(ROOT/'reference/Plantilla Finanzas.docx (3).pdf') as pdf:
    style=[]
    for i in [7,14,28,29,35,50]:
        page=pdf.pages[i]
        fonts=collections.Counter((c['fontname'],round(c['size'],1)) for c in page.chars)
        ys=sorted(set(round(c['top'],1) for c in page.chars if 'TimesNewRomanPSMT' in c['fontname'] and abs(c['size']-11)<.2))
        style.append({'page':i+1,'width':page.width,'height':page.height,'fonts':[(list(k),v) for k,v in fonts.most_common(4)],'lineDeltas':collections.Counter(round(b-a,1) for a,b in zip(ys,ys[1:]) if b-a>5).most_common(3)})
    (OUT/'reference-style.json').write_text(json.dumps(style,ensure_ascii=False,indent=2),encoding='utf-8')
    # Re-read all PDF pages as source text, without reproducing private PDFs as deliverables.
for file in (ROOT/'reference').glob('*.pdf'):
    from pypdf import PdfReader
    reader=PdfReader(file)
    text='\n'.join(f'PÁGINA {i+1}\n'+(page.extract_text() or '') for i,page in enumerate(reader.pages))
    (OUT/(file.stem+'.txt')).write_text(text,encoding='utf-8')
(OUT/'source-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
test_xml=next((ROOT/'backend/target/surefire-reports').glob('TEST-*WorkflowIntegrationTest.xml')).read_text(encoding='utf-8')
versions={}
for lib,version in re.findall(r'(spring-security-core|spring-data-jpa|hibernate-core|flyway-core|mysql-connector-j|junit-jupiter-api|mockito-core|HikariCP|spring-webmvc)-([0-9][^/\\;<" ]*)\.jar',test_xml):versions[lib]=version
(OUT/'resolved-versions.json').write_text(json.dumps(versions,indent=2),encoding='utf-8')
probe=Document();probe.sections[0].page_height=Cm(29.7);probe.sections[0].page_width=Cm(21)
probe.add_paragraph('Verificación del renderizado del capítulo 6 de FiadoYa.')
probe.save(OUT/'render-probe.docx')
print(json.dumps({'sourceFilesRead':len(manifest),'resolvedVersions':versions,'referenceStyle':style[:2]},ensure_ascii=True))
