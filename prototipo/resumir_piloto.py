"""Genera métricas de ejecución, sin confundirlas con etiquetas ocultas de la API."""
import json,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'vendor'))
from tokenizers import Tokenizer
def main():
    tokenizer=Tokenizer.from_file(str(ROOT/'fuentes/qwen25-tokenizer.json'))
    corpus=json.loads((ROOT/'resultados/tokenizacion.json').read_text(encoding='utf8'))
    lang={}
    for name,key in [('es','textos_es'),('en','textos_en')]:
        words=sum(len(t.split()) for t in corpus[key]);tokens=sum(len(tokenizer.encode(t).ids) for t in corpus[key])
        lang[name]={'palabras':words,'tokens_texto':tokens,'tokens_por_palabra':tokens/words}
    lang['factor_es_en']=lang['es']['tokens_por_palabra']/lang['en']['tokens_por_palabra']
    records=[]
    for i in range(1,301):
        path=ROOT/f'resultados/piloto_qwen25/{i}.json'
        if path.exists():records.append(json.loads(path.read_text(encoding='utf8')))
    seconds=[r['segundos'] for r in records]
    disagreements=[{'id':r['prediction']['id'],'modelo':r['llm'],'decision_final':r['prediction']['riesgo'],'reglas':r['reglas']} for r in records if r['prediction']['riesgo']!=r['llm']['riesgo']]
    summary={'modelo':'qwen2.5:1.5b-instruct-q4_K_M','procesadas':len(records),'ocr':sum(r['ocr'] for r in records),'tokens_entrada':sum(r['prediction']['tokens_entrada'] for r in records),'tokens_salida':sum(r['prediction']['tokens_salida'] for r in records),'segundos_inferencia_suma':sum(seconds),'segundos_inferencia_mediana':statistics.median(seconds) if seconds else None,'revisar':sum(r['prediction']['riesgo']=='revisar' for r in records),'bajo':sum(r['prediction']['riesgo']=='bajo' for r in records),'reglas_incompletas':[r['prediction']['id'] for r in records if not r['reglas_completas']],'discrepancias_modelo_reglas':disagreements,'tokenizacion_corpus_sintetico_qwen25':lang,'alcance_tokens':'Llamadas válidas utilizadas en las predicciones; pruebas y llamada inicial truncada se reportan por separado. No representa lectura íntegra por LLM: recuperación de secciones salvo dos pruebas iniciales.'}
    (ROOT/'resultados/resumen_piloto.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('discrepancias_modelo_reglas',)},ensure_ascii=False))
if __name__=='__main__':main()
