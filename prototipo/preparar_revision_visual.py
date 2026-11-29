"""Recortes de originales para revisar códigos ilegibles por OCR; no altera historias."""
import json
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
summary=json.loads((ROOT/'resultados/resumen_piloto.json').read_text(encoding='utf8'))
ids=summary['reglas_incompletas']
for group,start in enumerate(range(0,len(ids),4),1):
    canvas=Image.new('RGB',(1250,4*340),'white');draw=ImageDraw.Draw(canvas)
    for index,hid in enumerate(ids[start:start+4]):
        im=Image.open(ROOT/f'datos/{hid}.png')
        crop=im.crop((40,780,min(im.width,1270),1090))
        canvas.paste(crop,(10,index*340+24))
        draw.text((10,index*340+5),f'Historia {hid}: imagen original, region diagnostico',fill='black')
    canvas.save(ROOT/f'resultados/revision_codigos_{group}.png')
print(ids)
