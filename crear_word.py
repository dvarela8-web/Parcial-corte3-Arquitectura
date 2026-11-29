"""Convierte las piezas originales del informe a texto y tablas editables en Word."""
import sys,runpy,re
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'vendor'))
from docx import Document
from docx.shared import Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,PageBreak,Spacer,Image
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
import fitz
captured=[]
original_build=SimpleDocTemplate.build
SimpleDocTemplate.build=lambda self,story,**kwargs:captured.extend(story)
try:runpy.run_path(str(ROOT/'crear_informe.py'),run_name='__captura__')
finally:SimpleDocTemplate.build=original_build
doc=Document();section=doc.sections[0]
section.page_width=Pt(595);section.page_height=Pt(842)
section.top_margin=section.bottom_margin=Pt(45)
section.left_margin=section.right_margin=Pt(48)
normal=doc.styles['Normal'];normal.font.name='Arial';normal.font.size=Pt(10)
normal.paragraph_format.line_spacing=Pt(14);normal.paragraph_format.space_after=Pt(8)
for name,size in [('Title',25),('Heading 1',18),('Heading 2',14)]:
    s=doc.styles[name];s.font.name='Arial';s.font.size=Pt(size);s.font.color.rgb=RGBColor(0,0,0)
    s.paragraph_format.keep_with_next=True
    s.paragraph_format.space_after=Pt(8)
doc.styles['Title'].font.bold=True
class Rich(HTMLParser):
    def __init__(self,p):super().__init__(convert_charrefs=True);self.p=p;self.bold=False;self.italic=False
    def handle_starttag(self,tag,attrs):
        if tag in ('b','strong'):self.bold=True
        if tag in ('i','em'):self.italic=True
        if tag=='br':self.p.add_run().add_break()
    def handle_endtag(self,tag):
        if tag in ('b','strong'):self.bold=False
        if tag in ('i','em'):self.italic=False
    def handle_data(self,data):
        run=self.p.add_run(data);run.bold=self.bold;run.italic=self.italic
pending=False
def paragraph(text,style=None):
    global pending
    p=doc.add_paragraph(style=style)
    if pending:p.paragraph_format.page_break_before=True;pending=False
    Rich(p).feed(text)
    return p
assets=ROOT/'resultados/word_diagramas';assets.mkdir(exist_ok=True)
diagram_index=0
for part in captured:
    if isinstance(part,PageBreak):pending=True
    elif isinstance(part,Spacer):
        if part.height>=18:
            p=paragraph('');p.paragraph_format.space_after=Pt(part.height)
            p.paragraph_format.line_spacing=Pt(1);p.paragraph_format.space_before=Pt(0)
    elif isinstance(part,Paragraph):
        style={'Title':'Title','Heading1':'Heading 1','Heading2':'Heading 2'}.get(part.style.name)
        p=paragraph(part.text.replace('LEEME.txt','prototipo/requirements.txt'),style)
        if part.style.name=='SmallES':
            for run in p.runs:run.font.size=Pt(8)
            p.paragraph_format.line_spacing=Pt(10);p.paragraph_format.space_after=Pt(6)
        if part.text=='Trabajo individual · Equipo académico 66: Daniel Varela.':
            paragraph('<b>Cédula:</b> [Escribe aquí tu cédula]')
            paragraph('<b>Grupo:</b> [Escribe aquí tu grupo]')
    elif isinstance(part,Table):
        if pending:paragraph('')
        rows=part._cellvalues;table=doc.add_table(rows=len(rows),cols=len(rows[0]));table.autofit=False
        for column,width in zip(table.columns,part._colWidths):column.width=Pt(width)
        table.style='Table Grid'
        for i,row in enumerate(rows):
            trPr=table.rows[i]._tr.get_or_add_trPr();trPr.append(OxmlElement('w:cantSplit'))
            if i==0:trPr.append(OxmlElement('w:tblHeader'))
            for j,value in enumerate(row):
                cell=table.cell(i,j);cell.width=Pt(part._colWidths[j]);p=cell.paragraphs[0]
                Rich(p).feed(value.text if isinstance(value,Paragraph) else str(value))
                p.paragraph_format.line_spacing=Pt(10);p.paragraph_format.space_after=Pt(4)
                for run in p.runs:run.font.size=Pt(8);run.bold=run.bold or i==0
                if i==0:
                    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'DCE6F1');cell._tc.get_or_add_tcPr().append(shade)
        paragraph('').paragraph_format.space_after=Pt(2)
    elif isinstance(part,Drawing):
        diagram_index+=1;pdf=renderPDF.drawToString(part)
        image=assets/f'diagrama_{diagram_index}.png'
        with fitz.open(stream=pdf,filetype='pdf') as source:source[0].get_pixmap(matrix=fitz.Matrix(3,3)).save(str(image))
        paragraph('').add_run().add_picture(str(image),width=Pt(part.width))
    elif isinstance(part,Image):
        paragraph('').add_run().add_picture(str(part.filename),width=Pt(part.drawWidth),height=Pt(part.drawHeight))
footer=section.footer.paragraphs[0]
footer.text='Daniel Varela | Arquitectura en la Nube | Caso ficticio'
for run in footer.runs:run.font.size=Pt(8)
doc.core_properties.author='Daniel Varela';doc.core_properties.title='IA privada para priorizar el riesgo de glosas'
doc.save(ROOT/'Informe_Daniel_Varela_editable.docx')
print('Word editable creado con campos de cédula y grupo.')
