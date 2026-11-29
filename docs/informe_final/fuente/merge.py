"""Inserta los capítulos 5, 6 y los anexos A-B (generados con pandoc) en el Informe Final."""
import re, shutil, sys, os, zipfile

B = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]          # carpeta con el docx original descomprimido
OUT = sys.argv[2]          # docx de salida
FONT = '<w:rFonts w:ascii="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman" w:hAnsi="Times New Roman"/>'

doc = open(f'{SRC}/word/document.xml', encoding='utf8').read()
rels = open(f'{SRC}/word/_rels/document.xml.rels', encoding='utf8').read()

counter = {'docpr': 1000, 'bm': 2000}


def add_font(rpr_inner):
    if '<w:rFonts' in rpr_inner:
        rpr_inner = re.sub(r'<w:rFonts[^>]*/>', FONT, rpr_inner)
    else:
        rpr_inner = FONT + rpr_inner
    return rpr_inner


def fix_runs(xml, size=None, bold=False):
    """Fuerza Times New Roman (y tamaño) en las w:r fuera de las ecuaciones."""
    parts = re.split(r'(<m:oMathPara>.*?</m:oMathPara>|<m:oMath>.*?</m:oMath>)', xml, flags=re.S)
    out = []
    for i, p in enumerate(parts):
        if i % 2 == 1:
            out.append(p)
            continue
        def run(m):
            r = m.group(0)
            extra = ''
            if size:
                extra += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
            if bold:
                extra += '<w:b/><w:bCs/>'
            if '<w:rPr>' in r:
                r = re.sub(r'<w:rPr>(.*?)</w:rPr>', lambda k: '<w:rPr>' + add_font(re.sub(r'<w:sz[^>]*/>|<w:szCs[^>]*/>', '', k.group(1)) if size else k.group(1)) + extra + '</w:rPr>', r, count=1, flags=re.S)
            else:
                r = re.sub(r'^<w:r>', '<w:r><w:rPr>' + FONT + extra + '</w:rPr>', r)
            return r
        p = re.sub(r'<w:r>.*?</w:r>', run, p, flags=re.S)
        out.append(p)
    return ''.join(out)


def fix_para(p, in_table=False):
    text = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))
    style = re.search(r'<w:pStyle w:val="([^"]+)"\s*/>', p)
    style = style.group(1) if style else None
    is_caption = bool(re.match(r'(Figura|Tabla) [0-9A-Z]', text))
    if style in ('BodyText', 'FirstParagraph', 'Compact', None):
        p = re.sub(r'<w:pStyle w:val="[^"]+"\s*/>', '', p)
        # lista con viñetas -> numId 2 del documento original
        if '<w:numPr>' in p:
            p = re.sub(r'<w:numId w:val="\d+"\s*/>', '<w:numId w:val="2"/>', p)
            p = re.sub(r'<w:ilvl w:val="\d+"\s*/>', '<w:ilvl w:val="0"/>', p)
            ppr_extra = '<w:spacing w:after="60"/><w:ind w:left="720" w:hanging="360"/><w:jc w:val="both"/>'
        elif in_table:
            ppr_extra = '<w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/>'
        elif '<w:drawing>' in p:
            ppr_extra = '<w:keepNext/><w:spacing w:before="120" w:after="60"/><w:jc w:val="center"/>'
        elif is_caption:
            ppr_extra = '<w:spacing w:after="200"/><w:jc w:val="both"/>'
            if text.startswith('Tabla'):
                ppr_extra = '<w:keepNext/><w:spacing w:before="120" w:after="80"/><w:jc w:val="both"/>'
        else:
            ppr_extra = '<w:spacing w:after="120"/><w:jc w:val="both"/>'
        if '<w:pPr>' in p:
            p = p.replace('<w:pPr>', '<w:pPr>' + ppr_extra, 1)
            # el orden de pPr: numPr debe ir antes de spacing/ind/jc
            m = re.search(r'<w:numPr>.*?</w:numPr>', p, flags=re.S)
            if m:
                p = p.replace(m.group(0), '', 1).replace('<w:pPr>', '<w:pPr>' + m.group(0), 1)
        else:
            p = re.sub(r'^<w:p>', '<w:p><w:pPr>' + ppr_extra + '</w:pPr>', p)
        size = 19 if in_table else (20 if is_caption else None)
        p = fix_runs(p, size=size)
    else:  # Heading2/Heading3
        if style == 'Heading3':
            p = fix_runs(p, size=24)
        else:
            p = fix_runs(p)
    return p


def fix_table(t):
    t = re.sub(r'<w:tblStyle w:val="Table"\s*/>',
               '<w:tblBorders><w:top w:val="single" w:sz="6" w:space="0" w:color="444444"/>'
               '<w:left w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/>'
               '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="444444"/>'
               '<w:right w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/>'
               '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/>'
               '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="BBBBBB"/></w:tblBorders>'
               '<w:tblCellMar><w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar>', t)
    t = re.sub(r'<w:tblW [^>]*/>', '<w:tblW w:w="5000" w:type="pct"/>', t)
    rows = re.findall(r'<w:tr>.*?</w:tr>|<w:tr .*?</w:tr>', t, flags=re.S)
    for i, row in enumerate(rows):
        new = re.sub(r'<w:p>.*?</w:p>|<w:p .*?</w:p>', lambda m: fix_para(m.group(0), in_table=True), row, flags=re.S)
        if i == 0:  # encabezado en negrita y sombreado
            new = re.sub(r'(<w:rPr>)', r'\1<w:b/><w:bCs/>', new)
            new = re.sub(r'<w:tcPr>', '<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="E8EEF7"/>', new)
            new = new.replace('<w:trPr>', '<w:trPr><w:tblHeader/>', 1) if '<w:trPr>' in new else re.sub(r'^(<w:tr[^>]*>)', r'\1<w:trPr><w:tblHeader/></w:trPr>', new)
        t = t.replace(row, new, 1)
    return t


def body_of(name):
    x = open(f'{B}/x_{name}/word/document.xml', encoding='utf8').read()
    body = re.search(r'<w:body>(.*)</w:body>', x, flags=re.S).group(1)
    body = re.sub(r'<w:sectPr.*?</w:sectPr>\s*$', '', body, flags=re.S)
    # imágenes: renombrar relaciones y copiar archivos
    grels = open(f'{B}/x_{name}/word/_rels/document.xml.rels', encoding='utf8').read()
    global rels
    for rid in sorted(set(re.findall(r'r:embed="(rId\d+)"', body))):
        target = re.search(rf'<Relationship [^>]*Id="{rid}"[^>]*>', grels).group(0)
        target = re.search(r'Target="([^"]+)"', target).group(1)
        new_id = f'rIdK{name}{rid[3:]}'
        fname = f'k_{name}_{os.path.basename(target)}'
        shutil.copy(f'{B}/x_{name}/word/{target}', f'{SRC}/word/media/{fname}')
        rels = rels.replace('</Relationships>', f'<Relationship Id="{new_id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{fname}"/></Relationships>')
        body = body.replace(f'r:embed="{rid}"', f'r:embed="{new_id}"')
    def docpr(m):
        counter['docpr'] += 1
        return f'<wp:docPr id="{counter["docpr"]}"'
    body = re.sub(r'<wp:docPr id="\d+"', docpr, body)
    body = re.sub(r'<pic:cNvPr id="\d+"', lambda m: '<pic:cNvPr id="0"', body)
    # marcadores: ids únicos
    bmap = {}
    def bm(m):
        old = m.group(2)
        if old not in bmap:
            counter['bm'] += 1
            bmap[old] = str(counter['bm'])
        return f'{m.group(1)}w:id="{bmap[old]}"'
    body = re.sub(r'(<w:bookmark(?:Start|End) [^>]*?)w:id="(\d+)"', bm, body)
    # bloques de nivel superior: tablas y párrafos
    out = []
    for m in re.finditer(r'<w:tbl>.*?</w:tbl>|<w:p>.*?</w:p>|<w:p .*?</w:p>|<w:p/>', body, flags=re.S):
        blk = m.group(0)
        out.append(fix_table(blk) if blk.startswith('<w:tbl>') else fix_para(blk))
    return ''.join(out)


# párrafos de nivel superior del documento original (excluye los de tablas)
def top_level_paras(x):
    body_start = x.index('<w:body>') + len('<w:body>')
    res, i = [], body_start
    pat = re.compile(r'<w:tbl>|<w:p[ >]|<w:sectPr')
    while True:
        m = pat.search(x, i)
        if not m or m.group(0) == '<w:sectPr':
            break
        if m.group(0) == '<w:tbl>':
            i = x.index('</w:tbl>', m.start()) + len('</w:tbl>')
            continue
        end = x.index('</w:p>', m.start()) + len('</w:p>')
        res.append((m.start(), end, ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', x[m.start():end]))))
        i = end
    return res


paras = top_level_paras(doc)
def find(title):
    for s, e, t in paras:
        if t.strip() == title:
            return s, e
    raise SystemExit(f'no encontrado: {title}')

h5 = find('5. Modelamiento'); h6 = find('6. Resultados'); h7 = find('7. Entregables del proyecto'); h10 = find('10. Anexos')
sect = doc.index('<w:sectPr', h10[1])

sec5, sec6, anex = body_of('sec5'), body_of('sec6'), body_of('anexos')
old6 = doc[h6[1]:h7[0]]

# título "Previo y pendiente de revisar" con el formato de los Heading1 del documento
head = doc[h6[0]:h6[1]]
head = re.sub(r'<w:bookmarkStart[^>]*/>|<w:bookmarkEnd[^>]*/>', '', head)
head = re.sub(r'(<w:t[^>]*>)[^<]*(</w:t>)', r'\1Previo y pendiente de revisar\2', head, count=1)
head = re.sub(r'(<w:r [^>]*>.*?</w:r>)(.*)(</w:p>)$', lambda m: m.group(1) + re.sub(r'<w:r [^>]*>.*?</w:r>', '', m.group(2), flags=re.S) + m.group(3), head, flags=re.S)
head = head.replace('<w:pPr>', '<w:pPr><w:pageBreakBefore/>', 1)
note = ('<w:p><w:pPr><w:jc w:val="both"/></w:pPr><w:r><w:rPr>' + FONT + '<w:i/></w:rPr>'
        '<w:t xml:space="preserve">Contenido que estaba escrito en el capítulo 6 antes de esta versión (secciones 6.3 a 6.5). '
        'Se conserva aquí para revisarlo; su contenido fue incorporado y actualizado en los capítulos 5 y 6.</w:t></w:r></w:p>')

new = (doc[:h5[1]] + sec5 + doc[h6[0]:h6[1]] + sec6 + doc[h7[0]:h10[1]]
       + anex + head + note + old6 + doc[sect:])
open(f'{SRC}/word/document.xml', 'w', encoding='utf8').write(new)
open(f'{SRC}/word/_rels/document.xml.rels', 'w', encoding='utf8').write(rels)

# reempaquetar
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(SRC):
        for f in files:
            full = os.path.join(root, f)
            arc = os.path.relpath(full, SRC)
            z.write(full, arc)
print('ok', len(doc), '->', len(new))
