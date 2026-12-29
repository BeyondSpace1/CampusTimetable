"""Render the filtered weekly timetable as editable tables or a print-ready PDF."""
import io,html
from rules import check
from pathlib import Path
BRAND=["CampusTimetable","Weekly schedule"]
WIDTHS=[[.2,.14,.27,.2,.19],[.09,.13,.61,.17],[.09,.068,.062]+[.078]*10]
def decode(q):
    tables=q['tables']
    check(isinstance(tables,list) and len(tables)==3)
    output=[]
    for n,(rows,widths) in enumerate(zip(tables,WIDTHS)):
        h=len(rows);w=len(widths)
        check((h==2,1<=h<=36,h==8)[n])
        grid=[['']*w for _ in rows];spans=[];headers=[];used=set()
        for i,row in enumerate(rows):
            j=0
            for txt,x,y,head in row:
                while (i,j) in used:j+=1
                check(type(x)==type(y)==int and 1<=x<=w-j and 1<=y<=h-i and isinstance(txt,str) and len(txt)<=3000)
                for a in range(i,i+y):
                    for b in range(j,j+x):
                        check((a,b) not in used);used.add((a,b))
                grid[i][j]=txt.strip()
                if head:headers.append((j,i,j+x-1,i+y-1))
                if x*y>1:spans.append((j,i,j+x-1,i+y-1))
        check(len(used)==h*w)
        output.append((grid,widths,spans,headers))
    sign=q['sign'];check(len(sign)==2 and all(isinstance(v,str) and len(v)<400 for v in sign))
    return output,sign

def word(q):
    from docx import Document
    from docx.shared import Pt,Mm
    from docx.enum.section import WD_ORIENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    tables,sign=decode(q)
    d=Document();s=d.sections[0];s.orientation=WD_ORIENT.LANDSCAPE;s.page_width=Mm(297);s.page_height=Mm(210)
    s.top_margin=s.bottom_margin=Mm(8);s.left_margin=s.right_margin=Mm(9)
    st=d.styles['Normal'];st.font.name='Calibri';st.font.size=Pt(7)
    st.paragraph_format.space_after=Pt(0);st.paragraph_format.line_spacing=1
    def put(c,txt,size,b=False):
        c.vertical_alignment=1;p=c.paragraphs[0];p.alignment=1
        r=p.add_run(txt);r.font.size=Pt(size);r.bold=b
    def table(h,widths,mm,borders=True):
        t=d.add_table(rows=h,cols=len(widths));t.autofit=False
        if borders:t.style='Table Grid'
        mar=OxmlElement('w:tblCellMar')
        for name in ('top','left','bottom','right'):
            v=OxmlElement('w:'+name);v.set(qn('w:w'),'22');v.set(qn('w:type'),'dxa');mar.append(v)
        t._tbl.tblPr.append(mar)
        for j,f in enumerate(widths):
            t.columns[j].width=Mm(mm*f)
            for cell in t.columns[j].cells:cell.width=Mm(mm*f)
        return t
    t=table(1,[.24,.60,.16],279,False)
    for i,text in enumerate(BRAND):
        put(t.cell(0,1),text+('\n' if i<1 else ''),[12,9,7,7,6][i],i<2)
    for n,(g,w,sp,heads) in enumerate(tables):
        d.add_paragraph().paragraph_format.line_spacing=Pt(4)
        t=table(len(g),w,[238,203,279][n])
        for x,y,X,Y in sp:t.cell(y,x).merge(t.cell(Y,X))
        for j,i,X,Y in heads:
            el=OxmlElement('w:shd');el.set(qn('w:fill'),'C9CCCE');t.cell(i,j)._tc.get_or_add_tcPr().append(el)
        for i,row in enumerate(g):
            tr=t.rows[i]._tr.get_or_add_trPr()
            tr.append(OxmlElement('w:cantSplit'))
            if n==2 and i<2:tr.append(OxmlElement('w:tblHeader'))
            t.rows[i].height=Mm(10 if n==2 and i>0 else 5)
            for j,v in enumerate(row):
                if v:put(t.cell(i,j),v,7 if n==2 and i>=2 else 8,i==0 or (n==2 and j==0))
    t=table(1,[.5,.5],279,False);t.rows[0].height=Mm(15)
    for i,x in enumerate(sign):put(t.cell(0,i),x,9,True)
    out=io.BytesIO();d.save(out);return out.getvalue()

def pdf(q):
    import copy
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.pagesizes import landscape,A4
    from reportlab.platypus import Table,Paragraph,TableStyle
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors
    tables,sign=decode(q);out=io.BytesIO();W,H=landscape(A4)
    c=Canvas(out,pagesize=(W,H));c.setTitle('Weekly timetable')
    def heading():
        y=H-28
        for i,text in enumerate(BRAND):
            c.setFont('Helvetica-Bold' if i<2 else 'Helvetica',[12,9,7,7,6][i]);c.drawCentredString(W/2+20,y,text);y-=11
        y-=3
        return y
    def layout(tables,size):
        parts=[]
        for n,(g,w,sp,heads) in enumerate(tables):
            style=ParagraphStyle('td',fontName='Helvetica',fontSize=size,leading=size*1.1,alignment=1)
            cells=[[Paragraph(html.escape(v).replace('\n','<br/>'),style) for v in r] for r in g]
            t=Table(cells,colWidths=[v*[680,580,W-50][n] for v in w],minRowHeights=[26 if n==2 and i>=2 else 14 for i in range(len(g))])
            ops=[('GRID',(0,0),(-1,-1),.55,colors.black),('VALIGN',(0,0),(-1,-1),'MIDDLE')]
            for side in ['LEFT','RIGHT','TOP','BOTTOM']:ops.append((side+'PADDING',(0,0),(-1,-1),1.6))
            for x,j,X,J in sp:ops.append(('SPAN',(x,j),(X,J)))
            for x,j,X,J in heads:ops.append(('BACKGROUND',(x,j),(X,J),colors.HexColor('#c9ccce')))
            t.setStyle(TableStyle(ops));_,h=t.wrap(W-50,H);parts.append((t,h))
        return parts
    y=heading()
    def fits(parts):return sum(h+6 for t,h in parts)<=y-68
    for size in (8,7.5,7,6.5):
        pages=[layout(tables,size)]
        if fits(pages[0]):break
    else:
        pages=[]
        g,w,sp,heads=tables[2]
        start=2
        while start<len(g):
            for end in range(len(g),start,-1):
                rows=copy.deepcopy(g[:2]+g[start:end])
                rows[2][1]=g[2][1]
                def trim(boxes):
                    out=[]
                    for x,a,X,b in boxes:
                        if b<2:out.append((x,a,X,b))
                        elif a<end and b>=start:
                            lo=max(a,start)-start+2;hi=min(b,end-1)-start+2
                            if x!=X or lo!=hi:out.append((x,lo,X,hi))
                    return out
                page=tables[:2]+[(rows,w,trim(sp),trim(heads))]
                parts=layout(page,7)
                if fits(parts):break
            else:raise ValueError('One day exceeds a page. Narrow the selection or use Word.')
            pages.append(parts);start=end
    for page,parts in enumerate(pages):
        if page:c.showPage();y=heading()
        for t,h in parts:y-=h;t.drawOn(c,25,y);y-=6
        for i,v in enumerate(sign):
            c.setFont('Helvetica-Bold',9)
            for k,line in enumerate(v.splitlines()):c.drawCentredString(W*(.25+.5*i),y-30-12*k,line)
        if len(pages)>1:c.drawCentredString(W/2,15,f'{page+1} / {len(pages)}')
    c.save();return out.getvalue()
