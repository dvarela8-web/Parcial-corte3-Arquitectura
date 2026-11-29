import json
from concurrent.futures import ThreadPoolExecutor
from piloto_laboratorios import DATA,text_for
def process(item):
    record=json.loads((DATA/f"{item['id']}.json").read_text(encoding='utf8'))
    text=text_for(record)
    print(f"OCR {item['id']}: {len(text)} caracteres",flush=True)
if __name__=='__main__':
    items=json.loads((DATA/'indice.json').read_text(encoding='utf8'))
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(process,[i for i in items if i['escaneada']]))
