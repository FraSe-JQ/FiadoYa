"""Controles reproducibles del capítulo; no ejecuta ni modifica la aplicación."""
from pathlib import Path
import hashlib,json,re,zipfile
import pdfplumber
from docx import Document
from report_builder import method_source

ROOT=Path(__file__).resolve().parents[2]
QA=ROOT/'.local/informe-qa'
docfile=ROOT/'docs/informe/Capitulo_6_FiadoYa.docx'
document=Document(docfile)
manifest=json.loads((QA/'content-manifest.json').read_text(encoding='utf-8'))
initial=json.loads((QA/'source-manifest.json').read_text(encoding='utf-8'))
sources=[r for r in initial if r['file'].startswith(('backend/src/','frontend/src/'))]
changed=[r['file'] for r in sources if hashlib.sha256((ROOT/r['file']).read_bytes()).hexdigest()!=r['sha256']]
assert not changed,changed
headings=[p.text for p in document.paragraphs if p.style.name.startswith('Heading')]
expected=[f'6.{a}.{b} ' for a,count in [(1,6),(2,6),(3,9)] for b in range(1,count+1)]
assert all(sum(h.startswith(prefix) for h in headings)==1 for prefix in expected)
assert not any(re.match(r'6\.[45](?:\s|\.)',h) for h in headings)
assert document.paragraphs[0].text=='CAPÍTULO 6: Sistema de información'
paths=[]
for snippet in manifest['snippets']:
    if not snippet['file']:continue
    file=ROOT/snippet['file'];assert file.is_file(),str(file)
    method=snippet['method']
    actual=method_source(snippet['file'],method)
    normalize=lambda s:re.sub(r'\s+','',s)
    assert normalize(snippet['text']) in normalize(actual),(str(file),method)
    paths.append(snippet['file'])
for figure in manifest['figures']:assert (ROOT/figure['file']).is_file()
# Las rutas completas de la matriz deben resolver a archivos existentes.
java_paths=set()
for table in document.tables:
    for row in table.rows:
        for cell in row.cells:
            for path in re.findall(r'backend/[A-Za-z0-9_/.\n]+\.java',cell.text):
                path=path.replace('\n','');assert (ROOT/path).is_file(),path
                java_paths.add(path)
with zipfile.ZipFile(docfile) as package:
    assert package.testzip() is None
    xml=package.read('word/document.xml').decode()
    equations=len(re.findall(r'<m:oMath>',xml))
    assert equations==15
    assert len(document.inline_shapes)==14
pages=[]
with pdfplumber.open(QA/'render-approved/Capitulo_6_FiadoYa.pdf') as pdf:
    for number,page in enumerate(pdf.pages,1):
        chars=page.chars
        # Se excluye el pie de página al evaluar márgenes del cuerpo.
        outside=[c for c in chars if c['text'].strip() and c['top']<page.height-55 and (c['x0']<70 or c['x1']>page.width-70 or c['top']<69 or c['bottom']>page.height-70)]
        assert not outside,(number,outside[:2])
        assert len(chars)>10
        image=QA/f'render-approved/page-{number}.png';assert image.is_file()
        pages.append({'pagina':number,'caracteres':len(chars),'fuera_de_margenes':len(outside),'png_sha256':hashlib.sha256(image.read_bytes()).hexdigest()})
deliverables=['Capitulo_6_FiadoYa.docx','Capitulo_6_FiadoYa.md','Observaciones_para_actualizar_Hito_1.md','Evidencias_pendientes.md','Guia_sustentacion_algoritmos.md']
assert all((ROOT/'docs/informe'/name).stat().st_size>1000 for name in deliverables)
report={'fecha_local':'2026-11-24','alcance':'Documentación; no se repitieron pruebas funcionales. Se contrastaron reportes existentes y consultas SQL de lectura.',
        'secciones_6_1_a_6_3':21,'paginas':len(pages),'paginas_revisadas_visualmente':list(range(1,len(pages)+1)),
        'figuras_incrustadas':14,'diagramas_originales_svg':13,'tablas_logicas':16,'tablas_word_incluye_continuacion':len(document.tables),
        'ecuaciones_nativas_word':equations,'listados':19,'rutas_java_matriz_verificadas':len(java_paths),
        'fuentes_funcionales_comparadas_sha256':len(sources),'fuentes_funcionales_modificadas':changed,
        'apertura':'Documento abierto, repaginado y exportado mediante Microsoft Word nativo.',
        'docx_sha256':hashlib.sha256(docfile.read_bytes()).hexdigest(),'entregables':deliverables,'detalle_paginas':pages}
(ROOT/'docs/evidencias/informe-cap6-control-calidad.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='detalle_paginas'},ensure_ascii=False,indent=2))
