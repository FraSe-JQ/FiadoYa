from pathlib import Path
import re,json,textwrap
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION_START,WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/informe';OUT.mkdir(parents=True,exist_ok=True)

def method_source(file,method):
    source=(ROOT/file).read_text(encoding='utf-8')
    pattern=r'(?:public|private|protected)\s+(?:static\s+)?[\w<>,.? \[\]\n]+?\s+'+re.escape(method)+r'\s*\('
    match=re.search(pattern,source)
    if not match:raise RuntimeError(f'Método no encontrado: {file}::{method}')
    start=source.rfind('\n',0,match.start())+1;opening=source.index('{',match.end())
    depth=1;index=opening+1;quote=None;escape=False
    while depth:
        ch=source[index]
        if quote:
            if escape:escape=False
            elif ch=='\\':escape=True
            elif ch==quote:quote=None
        elif ch in ['"',"'"]:quote=ch
        elif ch=='{':depth+=1
        elif ch=='}':depth-=1
        index+=1
    return textwrap.dedent(source[start:index]).rstrip()

def math_node(value):
    if isinstance(value,str):
        node=OxmlElement('m:r');t=OxmlElement('m:t');t.text=value;t.set(qn('xml:space'),'preserve');node.append(t);return node
    kind,*parts=value
    if kind=='seq':
        node=OxmlElement('m:e')
        for part in parts:node.append(math_node(part))
        return node
    if kind=='frac':
        node=OxmlElement('m:f')
        for name,part in zip(['num','den'],parts):
            child=OxmlElement('m:'+name);append_math(child,part);node.append(child)
        return node
    node=OxmlElement('m:sSup' if kind=='sup' else 'm:sSub')
    for name,part in zip(['e','sup' if kind=='sup' else 'sub'],parts):
        child=OxmlElement('m:'+name);append_math(child,part);node.append(child)
    return node

def append_math(parent,value):
    if isinstance(value,tuple) and value[0]=='seq':
        for part in value[1:]:append_math(parent,part)
    else:parent.append(math_node(value))

class Report:
    def __init__(self):
        self.doc=Document();self.md=[];self.figures=[];self.tables=[];self.snippets=[];self.equations=[];self.landscape=False
        self.page(self.doc.sections[0],False)
        styles=self.doc.styles
        for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Caption']:
            style=styles[name];style.font.name='Times New Roman';style.font.color.rgb=RGBColor(0,0,0)
            style._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'Times New Roman')
            fonts=style._element.get_or_add_rPr().get_or_add_rFonts()
            for attr in list(fonts.attrib):
                if 'theme' in attr.lower():del fonts.attrib[attr]
            paragraph_properties=style._element.find(qn('w:pPr'))
            if paragraph_properties is not None:
                for border in list(paragraph_properties.findall(qn('w:pBdr'))):paragraph_properties.remove(border)
        styles['Normal'].font.size=Pt(11);styles['Normal'].paragraph_format.line_spacing=1.15
        styles['Normal'].paragraph_format.space_after=Pt(6)
        for name,size in [('Title',12),('Heading 1',12),('Heading 2',11),('Heading 3',11)]:
            s=styles[name];s.font.size=Pt(size);s.font.bold=True;s.paragraph_format.space_before=Pt(12);s.paragraph_format.space_after=Pt(8);s.paragraph_format.keep_with_next=True
        styles['Title'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
        styles['Caption'].font.size=Pt(10);styles['Caption'].paragraph_format.space_after=Pt(4)
        self.doc.core_properties.title='CAPÍTULO 6: Sistema de información'
        self.doc.core_properties.author='Grupo 4 — SI642'
        self.doc.core_properties.subject='Conectividad, base de datos y código fuente de FiadoYa'
        footer=self.doc.sections[0].footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
        field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    def page(self,section,landscape):
        section.orientation=WD_ORIENT.LANDSCAPE if landscape else WD_ORIENT.PORTRAIT
        section.page_width=Cm(29.7 if landscape else 21);section.page_height=Cm(21 if landscape else 29.7)
        section.top_margin=section.bottom_margin=section.left_margin=section.right_margin=Cm(2.54)
        section.header_distance=section.footer_distance=Cm(1.27)
    def orientation(self,landscape):
        if self.landscape!=landscape:
            self.page(self.doc.add_section(WD_SECTION_START.NEW_PAGE),landscape);self.landscape=landscape
    def heading(self,text,level=1):
        if self.landscape:self.orientation(False)
        self.doc.add_paragraph(text,'Title' if level==0 else 'Heading '+str(level));self.md.append('#'*(level+1)+' '+text+'\n')
    def p(self,text,small=False,keep=False):
        p=self.doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.LEFT if small else WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.keep_with_next=keep
        for i,part in enumerate(re.split(r'(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*)',text)):
            run=p.add_run(part[1:-1] if part.startswith('`') else part[2:-2] if part.startswith('**') else part[1:-1] if part.startswith('*') else part)
            if part.startswith('`'):run.font.name='Consolas';run.font.size=Pt(9)
            elif part.startswith('**'):run.bold=True
            elif part.startswith('*'):run.italic=True
            if small:run.font.size=Pt(9.5)
        self.md.append(text+'\n');return p
    def paragraphs(self,text):
        for p in textwrap.dedent(text).strip().split('\n\n'):self.p(' '.join(p.split()))
    def table(self,title,headers,rows,widths=None,continuation=False):
        number=len(self.tables)+(0 if continuation else 1)
        if not continuation:self.tables.append({'number':number,'title':title,'rows':len(rows)})
        else:self.tables[-1]['rows']+=len(rows)
        p=self.doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.paragraph_format.space_before=Pt(8);p.paragraph_format.space_after=Pt(3)
        p.add_run(f'Tabla 6.{number}'+(' (continuación)' if continuation else '')).bold=True
        p=self.doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(5);p.add_run(title).italic=True
        table=self.doc.add_table(rows=1,cols=len(headers));table.alignment=WD_TABLE_ALIGNMENT.CENTER;table.autofit=False
        width=sum(widths) if widths else (24.5 if self.landscape else 15.9)
        widths=widths or [width/len(headers)]*len(headers)
        for col,size in zip(table.columns,widths):col.width=Cm(size)
        pr=table._tbl.tblPr;borders=OxmlElement('w:tblBorders')
        for edge in ['top','left','bottom','right','insideH','insideV']:
            el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'D9D9D9');borders.append(el)
        pr.append(borders)
        margins=OxmlElement('w:tblCellMar')
        for side in ['top','left','bottom','right']:
            el=OxmlElement('w:'+side);el.set(qn('w:w'),'85');el.set(qn('w:type'),'dxa');margins.append(el)
        pr.append(margins)
        repeat=OxmlElement('w:tblHeader');table.rows[0]._tr.get_or_add_trPr().append(repeat)
        for ri,data in enumerate([headers]+list(rows)):
            row=table.rows[0] if ri==0 else table.add_row()
            no_split=OxmlElement('w:cantSplit');row._tr.get_or_add_trPr().append(no_split)
            for ci,(cell,value,cw) in enumerate(zip(row.cells,data,widths)):
                cell.width=Cm(cw);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p=cell.paragraphs[0];p.paragraph_format.line_spacing=1.05;p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2)
                p.paragraph_format.keep_with_next=False
                value=str(value)
                display=value
                if self.landscape and ri>0 and headers[0]=='Apartado del informe':
                    if ci in [2,4]:
                        display=';\n'.join(part.rsplit('/',1)[0]+'/\n'+part.rsplit('/',1)[1] for part in value.split('; '))
                    elif ci==3:display=value.replace('.', '.\n').replace('; ',';\n')
                if len(headers)>1 and headers[1]=='Endpoint':display=display.replace('S/','/api/stores/{storeId}/')
                run=p.add_run(display);run.font.name='Times New Roman';run.font.size=Pt(9 if self.landscape else 9.5)
                if self.landscape and ri>0 and headers[0]=='Apartado del informe' and ci==3:run.font.size=Pt(8)
                if ri==0:
                    run.bold=True;shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E7EDF4');cell._tc.get_or_add_tcPr().append(shade)
                p.alignment=WD_ALIGN_PARAGRAPH.LEFT
                if value and re.fullmatch(r'[0-9., /%–-]+',value):p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        self.md.append(f'**Tabla 6.{number}'+(' (continuación)' if continuation else '')+f'. {title}**\n\n'+' | '.join(headers)+'\n'+' | '.join(['---']*len(headers))+'\n'+'\n'.join(' | '.join(str(v).replace('S/','/api/stores/{storeId}/').replace('\n','<br>') for v in row) for row in rows)+'\n')
        self.doc.add_paragraph().paragraph_format.space_after=Pt(0)
    def equation(self,name,plain,tree):
        self.equations.append({'id':name,'plain':plain});p=self.doc.add_paragraph();p.paragraph_format.space_before=Pt(5);p.paragraph_format.space_after=Pt(8);p.paragraph_format.keep_together=True
        mp=OxmlElement('m:oMathPara');math=OxmlElement('m:oMath');append_math(math,tree);mp.append(math);p._p.append(mp)
        self.md.append(plain+'\n')
    def code(self,title,text,file=None,method=None,language='java'):
        number=len(self.snippets)+1;self.snippets.append({'number':number,'file':file,'method':method,'text':text})
        p=self.doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.paragraph_format.space_before=Pt(8);p.add_run(f'Listado 6.{number}. {title}').bold=True
        if file:self.p('Archivo: `'+file+'`'+(f'. Método: `{method}`.' if method else '.'),small=True,keep=True)
        lines=text.splitlines()
        for i,line in enumerate(lines):
            p=self.doc.add_paragraph();p.paragraph_format.line_spacing=1.0;p.paragraph_format.space_after=Pt(0);p.paragraph_format.left_indent=Cm(.15);p.paragraph_format.keep_with_next=(i<len(lines)-1 and len(lines)<28)
            run=p.add_run(line);run.font.name='Consolas';run.font.size=Pt(9)
        self.doc.add_paragraph().paragraph_format.space_after=Pt(0)
        self.md.append(f'**Listado 6.{number}. {title}**\n\n'+(('Archivo: `'+file+'`'+(f'. Método: `{method}`.' if method else '.'))+'\n\n' if file else '')+'```'+language+'\n'+text+'\n```\n')
    def method(self,title,file,method):self.code(title,method_source(file,method),file,method)
    def figure(self,title,name,note='',landscape=False,width=None):
        original=self.landscape
        if landscape:
            if self.landscape:self.doc.add_page_break()
            else:self.orientation(True)
        path=ROOT/'docs/diagramas/capitulo6'/f'{name}.png'
        number=len(self.figures)+1;self.figures.append({'number':number,'title':title,'file':path.relative_to(ROOT).as_posix()})
        p=self.doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(2);p.add_run(f'Figura 6.{number}').bold=True
        p=self.doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(4);p.add_run(title).italic=True
        p=self.doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(3)
        p.paragraph_format.line_spacing=1.0
        p.add_run().add_picture(str(path),width=Cm(width or (19.5 if self.landscape else 15.8)))
        self.p('Nota. Elaboración propia. '+note,small=True)
        self.md.append(f'**Figura 6.{number}. {title}**\n\n![{title}](../diagramas/capitulo6/{name}.png)\n\nNota. Elaboración propia. {note}\n')
    def image(self,title,path,note='',width=15.8):
        number=len(self.figures)+1;self.figures.append({'number':number,'title':title,'file':path.relative_to(ROOT).as_posix()})
        p=self.doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.add_run(f'Figura 6.{number}').bold=True
        p=self.doc.add_paragraph();p.paragraph_format.keep_with_next=True;p.add_run(title).italic=True
        p=self.doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True;p.add_run().add_picture(str(path),width=Cm(width))
        self.p('Nota. Captura real del aplicativo. '+note,small=True)
        self.md.append(f'**Figura 6.{number}. {title}**\n\n![{title}](../evidencias/{path.name})\n\nNota. Captura real del aplicativo. {note}\n')
    def save(self):
        target=OUT/'Capitulo_6_FiadoYa.docx';self.doc.save(target)
        (OUT/'Capitulo_6_FiadoYa.md').write_text('\n'.join(self.md),encoding='utf-8')
        manifest={'figures':self.figures,'tables':self.tables,'equations':self.equations,'snippets':self.snippets}
        (ROOT/'.local/informe-qa/content-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'docx':str(target),'figures':len(self.figures),'tables':len(self.tables),'equations':len(self.equations),'snippets':len(self.snippets)},ensure_ascii=True))
