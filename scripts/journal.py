# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT

"""Build a new editable paper from local JSON or compare a DOCX with the source tables."""
import argparse, json, math, re, sys, os, zipfile, io, hashlib
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT

def el(tag,**kw):
    obj=OxmlElement(tag)
    for k,v in kw.items():obj.set(qn(k.replace('_',':')),str(v))
    return obj

def read_spec(src):
    if src.stat().st_size>8 * 1024 * 1024:raise ValueError("JSON exceeds 8 MiB")
    sp=json.loads(src.read_text('utf-8-sig'))
    if not isinstance(sp,dict) or not isinstance(sp.get('blocks'),list) or not sp['blocks']:raise ValueError('Need nonempty blocks')
    for b in sp['blocks']:
        if b['type'] not in ('title','sub','h1','h2','p','lead','note','eq','ref','table','figure','page'):raise ValueError('Unknown block '+str(b['type']))
        if b['type']=='table':
            if not b.get('caption') or not b.get('rows') or not b.get('header'):raise ValueError('Need caption, header and rows')
            width=b.get('widths',[1]*len(b['header']))
            if len(width)!=len(b['header']) or not all(math.isfinite(x) and x>0 for x in width):raise ValueError('Check widths')
            grid=[b['header']]+b['rows']
            for row in grid:
                if not isinstance(row,list) or len(row)!=len(width) or not all(isinstance(c,str) for c in row):
                    raise ValueError('Pass each displayed cell as a string in a rectangular table')
        if b['type']=='figure':
            if not b.get('caption'):raise ValueError('Missing figure caption')
            raw=Path(b['path'])
            if raw.is_absolute() or '..' in raw.parts:raise ValueError('Use a local relative image path')
            f=(src.parent/raw).resolve(strict=True)
            if not f.is_relative_to(src.parent.resolve()) or not f.is_file() or f.suffix.lower() not in ('.png','.jpg','.jpeg') or f.stat().st_size>35_000_000:raise ValueError('Invalid local image')
    return sp

def equation(p,value):
    o=el('m:oMath')
    def part(parent,val):
        r=el('m:r');t=el('m:t');t.text=val;r.append(t);parent.append(r)
    for seg in re.split(r'([A-Za-zΑ-ω]+[_^]\{[^{}]+\})',value):
        m=re.fullmatch(r'([A-Za-zΑ-ω]+)([_^])\{([^{}]+)\}',seg)
        if not seg:continue
        if not m:part(o,seg);continue
        tag='Sub' if m[2]=='_' else 'Sup'
        sub=el('m:s'+tag);base=el('m:e');part(base,m[1]);sub.append(base)
        tail=el('m:'+tag.lower());part(tail,m[3]);sub.append(tail);o.append(sub)
    p._p.append(o)

def build(src):
    data=read_spec(src)
    d=Document();s=d.sections[0]
    s.page_width=Cm(21);s.page_height=Cm(29.7);s.left_margin=s.right_margin=Cm(2.25)
    s.top_margin=Cm(2.05);s.bottom_margin=Cm(2.05);s.header_distance=Cm(1.03);s.footer_distance=Cm(1.03)
    opt=data.get('style',{})
    profile=data.get('profile',opt.get('profile','cn'))
    if profile not in ('cn','en'): raise ValueError('Use profile cn or en')
    english=profile=='en'
    body=float(opt.get('body',11 if english else 10.5));bs=float(opt.get('leading',16.5 if english else 18))
    def font(run,pt,zh='宋体',bold=False):
        run.font.name=opt.get('latin','Times New Roman');run.font.size=Pt(pt);run.bold=bold
        run.font.color.rgb=RGBColor(0,0,0)
        run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),opt.get('heading_font','黑体') if zh=='黑体' else opt.get('cjk','宋体'))
        return run
    for style in ['Normal','Title','Heading 1','Heading 2','Caption','Subtitle','Footer','Header']:
        st=d.styles[style]
        st.font.name=opt.get('latin','Times New Roman');st.font.size=Pt(body)
        st.font.color.rgb=RGBColor(0,0,0);st.font.italic=False;st.font.bold=False
        st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),opt.get('cjk','宋体'))
        pr=st._element.get_or_add_pPr()
        for b in pr.findall(qn('w:pBdr')):pr.remove(b)
    def fmt(p,align=Align.JUSTIFY,line=bs,bef=0,aft=0,keep=False):
        q=p.paragraph_format;q.space_after=Pt(aft);q.space_before=Pt(bef);q.line_spacing=Pt(line)
        q.keep_with_next=keep;q.keep_together=False;q.widow_control=True
        q.first_line_indent=Pt(0);p.alignment=align
        p._p.get_or_add_pPr().append(el('w:snapToGrid',w_val='0'))
        return p
    c=d.core_properties;c.language='en-US' if english else 'zh-CN';c.title=data.get('title','');c.subject='';c.keywords='';c.comments='';c.author='';c.last_modified_by=''
    if data.get('header'):
        p=fmt(s.header.paragraphs[0],Align.CENTER,13);font(p.add_run(data['header']),9)
        bb=el('w:pBdr');bb.append(el('w:bottom',w_val='single',w_sz='4',w_space='3',w_color='000000'));p._p.pPr.append(bb)
    fp=fmt(s.footer.paragraphs[0],Align.RIGHT if english else Align.CENTER,14)
    if not english:font(fp.add_run('·  '),9)
    fp._p.append(el('w:fldSimple',w_instr='PAGE'))
    if not english:font(fp.add_run('  ·'),9)
    pending=False
    def para(kind,tx='',b=None):
        nonlocal pending
        b=b or {}
        size,lead,alignment,before,after,head,keep={
          'title':(17,28,Align.CENTER,0,7,1,1),'sub':(11,18,Align.CENTER,0,5,0,1),
          'h1':(13,21,Align.CENTER,7,4,1,1),'h2':(11,18,Align.LEFT,5,2,1,1),
          'p':(body,bs,Align.JUSTIFY,0,1,0,0),'lead':(body,bs,Align.JUSTIFY,0,2,0,0),
          'note':(9,13.5,Align.JUSTIFY,2,3,0,0),'eq':(11,21,Align.CENTER,2,3,0,0),
          'ref':(9.5,14.2,Align.LEFT,0,2.7,0,0),'cap':(10,15,Align.CENTER,4,3,1,1),
          'pic':(9,12,Align.CENTER,3,1,0,1)}[kind]
        if english:
            if kind in ('cap','h1','h2','note','lead'): alignment=Align.LEFT
            if kind=='title':size,lead=16,21
            if kind=='h1':size,lead=12,18
            if kind=='h2':size,lead=11,16
            if kind=='note':lead=12
        st={'title':'Title','sub':'Subtitle','h1':'Heading 1','h2':'Heading 2','cap':'Caption'}.get(kind,'Normal')
        p=fmt(d.add_paragraph(style=st),alignment,b.get('leading',lead),0 if pending else before,after,bool(keep))
        if pending:p.paragraph_format.page_break_before=True;pending=False
        if kind=='p':p.paragraph_format.first_line_indent=Pt(14 if english else body*2)
        if kind=='ref':p.paragraph_format.left_indent=Pt(19);p.paragraph_format.first_line_indent=Pt(-19);p.paragraph_format.keep_together=True
        if kind=='eq':equation(p,tx)
        elif kind=='pic':p.paragraph_format.line_spacing=1.0
        else:
            if b.get('label'):font(p.add_run(b['label']+'  '),size,'黑体',english)
            if b.get('url'):
                if not re.match(r'^https?://[^\s]+$',b['url']):raise ValueError('Invalid reference URL')
                target=p.part.relate_to(b['url'], RT.HYPERLINK,is_external=True)
                h=el('w:hyperlink',r_id=target);r=font(p.add_run(tx),size);h.append(r._r);p._p.append(h)
            else:font(p.add_run(tx),size,'黑体' if head else '宋体',english and bool(head))
        return p
    def table(b):
        para('cap',b['caption'])
        grid=[b['header']]+b['rows'];width=b.get('widths',[1]*len(grid[0]));pt=b.get('size',opt.get('table',9.5))
        t=d.add_table(rows=len(grid),cols=len(width));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
        bx=el('w:tblBorders')
        for z in ['top','left','bottom','right','insideH','insideV']:
            bx.append(el('w:'+z,w_val='single' if z in ('top','bottom') else 'nil',w_sz='9',w_color='000000'))
        t._tbl.tblPr.append(bx)
        for j,v in enumerate(width):t.columns[j].width=Cm(16.5*v/sum(width))
        align=b.get('align','L'+'C'*(len(width)-1))
        if len(align)!=len(width):raise ValueError('Check align length')
        for i,(row,values) in enumerate(zip(t.rows,grid)):
            props=row._tr.get_or_add_trPr();props.append(el('w:cantSplit'))
            if i==0:props.append(el('w:tblHeader'))
            for j,(cell,val) in enumerate(zip(row.cells,values)):
                cell.width=t.columns[j].width;cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                p=fmt(cell.paragraphs[0],{'L':Align.LEFT,'C':Align.CENTER,'R':Align.RIGHT}[align[j]],b.get('row_height',pt+4.4),.65,.65,i==0 or i in b.get('keep_rows',[]) or (i==len(grid)-1 and bool(b.get('note'))))
                font(p.add_run(val),pt)
                if i==0 or i in b.get('rules_after',[]):
                    border=el('w:tcBorders');border.append(el('w:bottom',w_val='single',w_sz='4',w_color='000000'));cell._tc.get_or_add_tcPr().append(border)
        if b.get('note'):para('note',b['note'])
    for b in data['blocks']:
        kind=b['type']
        if kind=='page':pending=True
        elif kind=='table':table(b)
        elif kind=='figure':
            a=para('pic');z=a.add_run().add_picture(str(src.parent/b['path']),width=Cm(min(16.5,float(b.get('width',16)))))
            z._inline.docPr.set('descr',b.get('alt',b['caption']))
            para('cap',b['caption']).paragraph_format.keep_with_next=bool(b.get('note'))
            if b.get('note'):para('note',b['note'])
        else:para(kind,b['text'],b)
    buf=io.BytesIO();d.save(buf);return buf.getvalue()

def audit(path,spec=None):
    with zipfile.ZipFile(path) as z:
        if sum(r.file_size for r in z.infolist())>140_000_000:raise ValueError('Oversized package')
        if z.testzip():raise ValueError('Corrupt Word package')
    d=Document(path)
    tables=[[[c.text for c in row.cells] for row in t.rows] for t in d.tables]
    mismatches=[];pt=[p.text for p in d.paragraphs]
    if spec:
        data=read_spec(spec);wanted=[b for b in data['blocks'] if b['type']=='table']
        if len(tables)!=len(wanted):mismatches.append('table count')
        for n,(t,b) in enumerate(zip(tables,wanted),1):
            desired=[b['header']]+b['rows']
            if len(t)!=len(desired):mismatches.append('rows in table '+str(n))
            for i,(row,rr) in enumerate(zip(t,desired)):
                if len(row)!=len(rr):mismatches.append(f'table {n} row {i} size')
                for j,(x,y) in enumerate(zip(row,rr)):
                    if x!=y:mismatches.append(f'table {n}, row {i}, column {j+1}')
        figs=[b for b in data['blocks'] if b['type']=='figure']
        if len(d.inline_shapes)!=len(figs):mismatches.append('figure count')
        for n,(im,b) in enumerate(zip(d.inline_shapes,figs),1):
            rid=im._inline.graphic.graphicData.pic.blipFill.blip.embed
            if d.part.related_parts[rid].blob!=(spec.parent/b['path']).read_bytes():mismatches.append(f'figure {n} content')
        for b in wanted+figs:
            if b['caption'] not in pt:mismatches.append('caption '+b['caption'])
            if b.get('note') and b['note'] not in pt:mismatches.append('note '+b['caption'])
    return {'tables':len(tables),'cells':sum(len(row) for t in tables for row in t),'pictures':len(d.inline_shapes),
            'checked_against_spec':bool(spec),'mismatches':mismatches,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

if __name__=='__main__':
    ap=argparse.ArgumentParser();sp=ap.add_subparsers(dest='cmd',required=True)
    a=sp.add_parser('build');a.add_argument('spec',type=Path);a.add_argument('-o','--output',type=Path,required=True)
    a=sp.add_parser('check');a.add_argument('input',type=Path);a.add_argument('--spec',type=Path)
    a=ap.parse_args()
    if a.cmd=='build':
        if a.output.suffix.lower()!='.docx':ap.error('Use a new .docx path')
        raw=build(a.spec)
        with a.output.open('xb') as f:f.write(raw)
        a.input=a.output
    result=audit(a.input,a.spec);print(json.dumps(result,ensure_ascii=True))
    if result['mismatches']:sys.exit(1)
