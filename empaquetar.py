"""Paquete de entrega sin credenciales, corpus ni dependencias instaladas."""
from pathlib import Path
import zipfile,json
ROOT=Path(__file__).resolve().parent
selected=[ROOT/'Informe_Daniel_Varela.pdf',ROOT/'Informe_Daniel_Varela_editable.docx',ROOT/'crear_informe.py',ROOT/'crear_word.py',ROOT/'empaquetar.py',ROOT/'.gitignore']
selected+=list((ROOT/'prototipo').glob('*.py'))+list((ROOT/'prototipo').glob('*.ps1'))+list((ROOT/'prototipo').glob('*.txt'))
selected+=list((ROOT/'fuentes').glob('*.json'))
selected+=[ROOT/'resultados'/name for name in ('calculos.json','calculos.csv','tokenizacion.json','resumen_piloto.json','revision_visual.json','predicciones_laboratorios.json') if (ROOT/'resultados'/name).exists()]
selected+=list((ROOT/'ocr/tessdata').glob('*.traineddata'))
selected+=[ROOT/'resultados/evaluacion_laboratorios.json',ROOT/'resultados/captura_evaluacion.png']
secret_path=ROOT/'.secrets/equipo.json'
secret=json.loads(secret_path.read_text(encoding='utf8')).get('token','') if secret_path.exists() else ''
with zipfile.ZipFile(ROOT/'Proyecto_Daniel_Varela.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for path in selected:
        if not path.exists():continue
        data=path.read_bytes()
        if secret and secret.encode() in data:raise ValueError('Credencial detectada: paquete bloqueado')
        archive.writestr(path.relative_to(ROOT).as_posix(),data)
print('Paquete actualizado sin credenciales ni historias.')
