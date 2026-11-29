"""Aplica solo anotaciones verificadas en imágenes y normaliza predicciones finales."""
import json,hashlib
from piloto_laboratorios import ROOT,DATA,OUT,save
def main():
    annotations=json.loads((ROOT/'resultados/revision_visual.json').read_text(encoding='utf8'))
    tariffs=json.loads((DATA/'tarifas.json').read_text(encoding='utf8'))
    predictions=[]
    for hid in range(1,301):
        path=OUT/f'{hid}.json';record=json.loads(path.read_text(encoding='utf8'));p=record['prediction']
        note=annotations['historias'].get(str(hid))
        if note:
            invoice=json.loads((DATA/f'{hid}.json').read_text(encoding='utf8'))
            tariff=tariffs['eps'].get(invoice['eps'],{}).get(invoice['procedimiento'])
            evidence=[]
            if note['codigo_documentado']!=invoice['cie10_facturado']:
                evidence.append({'regla':'CIE10','facturado':invoice['cie10_facturado'],'documentado_visual':note['codigo_documentado']})
            if not note['soporte_completo']:evidence.append({'regla':'soporte','observacion':'Ausencia verificada visualmente'})
            if tariff and abs(invoice['valor_cop']-tariff['valor_cop'])>1:evidence.append({'regla':'tarifa','facturado':invoice['valor_cop'],'contrato':tariff['valor_cop']})
            mapping={'CIE10':'cie10_no_coincide','soporte':'falta_soporte','tarifa':'tarifa_contrato'}
            p['riesgo']='revisar' if evidence or not tariff else 'bajo'
            p.pop('causa',None)
            if evidence:p['causa']=mapping[evidence[0]['regla']]
            record['reglas']=evidence;record['reglas_completas']=bool(tariff)
            record['revision_visual']={**note,'archivo':f'{hid}.png','sha256_imagen':hashlib.sha256((DATA/f'{hid}.png').read_bytes()).hexdigest()}
            p['modelo']=p['modelo'].split(' + revisión visual')[0]+' + revisión visual';p['confianza']=.9
        elif not record['reglas_completas']:
            p['riesgo']='revisar';p['confianza']=.5
            if not record['reglas']:p.pop('causa',None)
        if p['riesgo']=='bajo':p.pop('causa',None)
        if p['tokens_entrada']<=0 or p['tokens_salida']<=0:raise ValueError('Faltan tokens reales')
        save(path,record);predictions.append(p)
    assert len(predictions)==300 and len({p['id'] for p in predictions})==300
    save(ROOT/'resultados/predicciones_laboratorios.json',predictions)
    print('300 predicciones verificadas; anotaciones visuales aplicadas. No se realizó envío.')
if __name__=='__main__':main()
