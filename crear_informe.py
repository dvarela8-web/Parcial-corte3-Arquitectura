from pathlib import Path
import sys,json,hashlib,csv,math
ROOT=Path(__file__).resolve().parent
pilot_path=ROOT/'resultados/resumen_piloto.json'
pilot=json.loads(pilot_path.read_text(encoding='utf8')) if pilot_path.exists() else {}
evaluation=json.loads((ROOT/'resultados/evaluacion_laboratorios.json').read_text(encoding='utf8'))
metric=evaluation['metrica']
sys.path.insert(0,str(ROOT/'vendor'))
from tokenizers import Tokenizer
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, Image
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.graphics.shapes import Drawing,Rect,String,Line,Polygon
from reportlab.lib.utils import simpleSplit

ES=[
'La paciente acudió al servicio de urgencias por dolor abdominal y fiebre. El médico registró los antecedentes, realizó la exploración y solicitó pruebas de laboratorio. El auditor debe comprobar que el diagnóstico facturado coincide con la evolución clínica y que los documentos necesarios están completos.',
'Durante la hospitalización se administraron los medicamentos prescritos y se verificaron los resultados de los exámenes. La epicrisis resume el tratamiento y las recomendaciones al egreso. Si falta la autorización requerida, se debe solicitar el soporte antes de radicar la factura ante la aseguradora.',
'El valor cobrado por el procedimiento se compara con la tarifa pactada en el contrato vigente. La inteligencia artificial identifica inconsistencias y presenta evidencia al auditor humano. No puede inventar un documento ausente, modificar la historia clínica ni aprobar automáticamente una cuenta médica.',
'La información de salud requiere confidencialidad, integridad y acceso restringido. Las copias de seguridad deben permanecer cifradas y los accesos se registran para su revisión. Una dificultad de lectura del documento escaneado obliga a revisar la imagen original antes de concluir que falta un soporte.'
]
EN=[
'The patient attended the emergency department with abdominal pain and fever. The physician recorded the medical history, performed the examination and requested laboratory tests. The auditor must check that the billed diagnosis matches the clinical course and that the required documents are complete.',
'During hospitalization the prescribed medicines were administered and examination results were checked. The discharge summary describes the treatment and recommendations. If a required authorization is missing, supporting documentation must be requested before submitting the invoice to the insurer.',
'The amount charged for the procedure is compared with the rate agreed in the current contract. Artificial intelligence identifies inconsistencies and presents evidence to the human auditor. It cannot invent a missing document, modify the medical record or automatically approve a medical bill.',
'Health information requires confidentiality, integrity and restricted access. Backups must remain encrypted and access events are logged for review. Difficulty reading a scanned document requires examining the original image before concluding that supporting documentation is missing.'
]
tok=Tokenizer.from_file(str(ROOT/'fuentes/qwen-tokenizer.json'))
def measure(texts):
    words=sum(len(s.split()) for s in texts); tokens=sum(len(tok.encode(s).ids) for s in texts)
    return {'palabras':words,'tokens':tokens,'tokens_por_palabra':tokens/words}
es=measure(ES);en=measure(EN);r=es['tokens_por_palabra']
measurement={'modelo':'Qwen/Qwen3-8B','fecha':'2026-11-28','corpus':'Cuatro pares sintéticos ES/EN redactados para el ensayo; no son historias de la API','es':es,'en':en,'factor_es_en':r/en['tokens_por_palabra'],'sha256_tokenizer':hashlib.sha256((ROOT/'fuentes/qwen-tokenizer.json').read_bytes()).hexdigest(),'textos_es':ES,'textos_en':EN}
(ROOT/'resultados/tokenizacion.json').write_text(json.dumps(measurement,ensure_ascii=False,indent=2),encoding='utf-8')
W=12000*1500+3000*15000
small_in=W*r+15000*500;large_in=W*r*.30+2250*800
small_out=15000*80;large_out=2250*200
inputs=small_in+large_in;outputs=small_out+large_out
api=small_in/1e6*.4+small_out/1e6*1.6+large_in/1e6*2+large_out/1e6*8
capex=120e6;opex=6e6;monthly=opex+capex/36
saving=18e9*.04*.75*.15;pess=saving/2
budget={'r':r,'palabras_mes':W,'small_input':small_in,'large_input':large_in,'small_output':small_out,'large_output':large_out,'normalized_api_usd':api,'capex_cop':capex,'opex_cop':opex,'coste_mensual_amortizado_cop':monthly,'ahorro_base_cop':saving,'ahorro_pesimista_cop':pess}
(ROOT/'resultados/calculos.json').write_text(json.dumps(budget,indent=2),encoding='utf-8')
with (ROOT/'resultados/calculos.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.writer(f);writer.writerow(['variable','valor']);writer.writerows(budget.items())

out=ROOT/'Informe_Daniel_Varela.pdf'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyES',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=8))
styles.add(ParagraphStyle(name='SmallES',fontName='Helvetica',fontSize=8,leading=10,spaceAfter=6))
styles['Title'].fontName='Helvetica-Bold';styles['Title'].textColor=colors.black;styles['Title'].fontSize=25
for k in ('Heading1','Heading2'):styles[k].textColor=colors.black
S=[]
def p(s): S.append(Paragraph(s,styles['BodyES']))
def h(s): S.append(Paragraph(s,styles['Heading1']))
def sh(s): S.append(Paragraph(s,styles['Heading2']))
def table(headers, rows, widths):
    data=[[Paragraph(str(x),styles['SmallES']) for x in headers]]+[[Paragraph(str(x),styles['SmallES']) for x in row] for row in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT'); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce6f1')),('GRID',(0,0),(-1,-1),.5,colors.HexColor('#d9d9d9')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]));S.append(t);S.append(Spacer(1,10))
def new(): S.append(PageBreak())
def diagram(labels):
    d=Drawing(480,len(labels)*47)
    for i,label in enumerate(labels):
        y=(len(labels)-i-1)*47+9
        d.add(Rect(15,y,450,35,rx=4,fillColor=colors.HexColor('#eef2f6'),strokeColor=colors.HexColor('#8090a0')))
        lines=simpleSplit(label,'Helvetica',9,430)
        for j,line in enumerate(lines): d.add(String(240,y+23-j*11,line,textAnchor='middle',fontName='Helvetica',fontSize=9))
        if i<len(labels)-1:
            d.add(Line(240,y,240,y-12));d.add(Polygon([237,y-8,243,y-8,240,y-13],fillColor=colors.black))
    S.append(d)
def num(n):return f'{n:,.2f}'.replace(',','X').replace('.',',').replace('X','.')

S.append(Spacer(1,65));S.append(Paragraph('IA privada para priorizar el riesgo de glosas',styles['Title']));S.append(Spacer(1,22))
p('<b>Clínica Caribe Salud Integral</b><br/>Caso ficticio de arquitectura en la nube')
p('<b>Daniel Varela</b><br/>Trabajo individual<br/>Ingeniería de Sistemas · Universidad de la Costa<br/>Docente: Ing. Rodolfo Cañas Cervantes<br/>28 de noviembre de 2026')
p('Trabajo individual · Equipo académico 66: Daniel Varela.')
S.append(Spacer(1,18))
if pilot.get('procesadas')==300:
    p('<b>Estado de la entrega:</b> procesamiento local de 300 historias, incluidas 60 con OCR, y evaluación del servidor completados. F1 de revisar: <b>0,9286</b>, superior a la meta de 0,70. El capítulo 6 incorpora la respuesta auténtica, su código y la captura aportada por el estudiante. El resultado corresponde al sistema híbrido con revisión visual asistida.')
else:
    p('<b>Estado de la entrega:</b> diseño actualizado y procesamiento real en curso. El capítulo 6 distingue las mediciones del piloto de los cálculos de producción; faltan completar el lote, la evaluación del servidor y la captura.')
p('Se propone una nube privada OpenStack en Colombia, con dos tamaños de modelo y revisión humana obligatoria. La compra de hardware queda condicionada a una prueba de rendimiento, calidad y operación; los presupuestos no son cotizaciones.')
new();h('Capítulo 0  Análisis propio')
table(['Dato exacto','Consecuencia y decisión'],[
('15.000 historias y 6 auditores a 120 historias/día','La capacidad teórica es 720/día y 15.840 en 22 días. No demuestra déficit mensual; hay congestión temporal o complejidad no reflejada en la tasa. Medir minutos por tipo y distribuir revisión antes del cierre.'),
('60 % de facturación en los últimos 5 días','No equivale necesariamente al 60 % de historias ni de palabras. Dimensionar un escenario explícito de 9.000 historias/5 días y medir la distribución real antes de comprar GPU.'),
('3.000 hospitalizaciones de 15.000 palabras','Aportan 45 de los 63 millones de palabras (71,43 %). Separar colas cortas/largas, limitar concurrencia por memoria y evitar truncar historias.'),
('45 % diagnóstico; 30 % soporte; 25 % contrato','El LLM no inventa un soporte ni conoce una tarifa ausente. Consultar contratos versionados con reglas y requerir corrección humana. El ROI conservador excluye tarifas.'),
('20 % PDF escaneado y TI de 3 personas sin IA','OCR previo, indicador de calidad y remisión a humano ante ilegibilidad. Contratar apoyo especializado, procedimientos de recuperación y entrenamiento; no asumir operación gratuita.'),
('Glosa inicial 10 % y pérdida definitiva 4 %','Son COP 1.800 y 720 millones/mes, respectivamente. No sumar ambas ni tratar lo recuperado tarde como pérdida definitiva. El ROI usa solo 720 millones.')],[158,322])
p('La muestra del prototipo tiene hospitalizaciones de unas 5.000 palabras; el dimensionamiento de producción conserva las 15.000 del caso. Tampoco conocemos duración real, formatos, hardware de los dos servidores, proporción de casos dudosos ni distribución monetaria por causa. Se conservan como incertidumbres, no como mediciones.')
new();h('Capítulo 1  Flujo de priorización')
p('Toda historia atraviesa el modelo pequeño Qwen3-8B, después de extraer texto o aplicar OCR local. Qwen3-32B interviene solo en casos ambiguos. No se habilita razonamiento extendido: se pide evidencia breve y salida JSON, sin una cadena de razonamiento extensa.')
diagram(['Ingreso 100 %: 15.000 historias mensuales con ID y control de integridad','Extracción: texto 80 % (12.000) | OCR local 20 % (3.000)','Qwen3-8B: 100 % | reglas de soporte y tarifas versionadas','Resolución directa 85 % | dudosas 15 % (2.250) a Qwen3-32B','Cola humana: revisar 30 % estimado | bajo 70 % estimado','Auditor humano 100 %: firma, corrige o pide soporte antes de facturar'])
p('Los porcentajes 15/85 y 30/70 son hipótesis de planificación, no resultados. Una salida dudosa, contradictoria o con confianza declarada menor de 0,85 se escala; el umbral no está calibrado. Cualquier duda persistente se etiqueta revisar. Debe ajustarse con validación separada y muestreo por tipo de historia.')
p('En el pico supuesto de 1.800 historias/día, el 30 % genera 540 revisiones prioritarias/día: cabe en la capacidad teórica de 720. Quedan 1.260 de bajo riesgo/día y solo 180 revisiones completas disponibles. Por eso el auditor debe revisar y firmar también las recomendaciones de bajo riesgo, y se debe medir ese tiempo abreviado. La IA no resuelve por sí sola el cuello de botella: se requiere preauditoría durante el mes y plan de contingencia.')
p('Ante OCR fallido o modelo caído se conserva la historia y se deriva a revisión manual. Nunca se convierte un fallo técnico en bajo riesgo. Se registran versión del modelo, prompt, evidencia, tokens, operador y decisión final.')
new();h('Capítulo 2  Tokens y capacidad')
p(f'Palabras mensuales = 12.000 × 1.500 + 3.000 × 15.000 = <b>{W:,}</b>. Se midió el tokenizador oficial de Qwen3-8B sobre cuatro pares de párrafos sintéticos ES/EN, conservados en resultados/tokenizacion.json. Español: {es["palabras"]} palabras y {es["tokens"]} tokens; inglés: {en["palabras"]} palabras y {en["tokens"]} tokens. Razón española r = <b>{r:.4f}</b> tokens/palabra; razón inglesa {en["tokens_por_palabra"]:.4f}; factor ES/EN {measurement["factor_es_en"]:.3f}. No es una constante universal ni una medición de las 300 historias; deberá recalcularse sobre la descarga real.')
p('Supuestos adicionales: 500 tokens de instrucciones/metadatos por historia pequeña; 80 de salida. Para 2.250 casos grandes se reservan 800 de instrucciones/metadatos y 200 de salida. Esos casos representan el 30 % de palabras por sesgo hacia historias largas; 15 % de casos no se confunde con 15 % de tokens. Las tarifas deben recuperarse por contrato, sin enviar el catálogo completo en producción.')
table(['Etapa','Entrada mensual','Salida mensual'],[('8B: 63 M × r + 15.000 × 500',num(small_in),num(small_out)),('32B: 63 M × r × 0,30 + 2.250 × 800',num(large_in),num(large_out)),('Total con relectura de dudosas',num(inputs),num(outputs))],[220,130,130])
p(f'Promedio en 30 días: {num(inputs/30)} tokens de entrada/día y {num(outputs/30)} de salida/día. Pico supuesto: 9.000 historias y 37,8 M de palabras en cinco días; {num(inputs*.6/5)} tokens de entrada/día y {num(outputs*.6/5)} de salida/día. En jornada de 8 h: {inputs*.6/5/28800:.1f} tokens/s de prefill y {outputs*.6/5/28800:.1f} tokens/s de generación agregados. Con reserva 2×: {inputs*.6/5/14400:.1f} y {outputs*.6/5/14400:.1f} tokens/s. Se dimensiona por pico, no por promedio.')
p('Estas tasas son necesidades, no rendimiento medido de una GPU. Probar mezcla real de contextos, latencia p95, OCR, concurrencia, tiempos de cola y reintentos. Un JSON de salida o una recuperación documental mayor modifica el presupuesto. Sensibilidad: para r entre 1,3 y 2,0, recalcular con el script, sin mantener costos fijos.')
new();h('Capítulo 2  Comparación económica')
p('Referencia comercial normalizada: GPT-4.1 mini a USD 0,40/1 M entrada y 1,60/1 M salida; GPT-4.1 a USD 2,00 y 8,00, consultados el 28/11/2026 en las fichas oficiales. Las fichas los marcan deprecated: sirven como benchmark documentado, no como recomendación de contratación. Revalidar modelo y disponibilidad para un piloto comercial.')
p(f'Costo normalizado = ({small_in/1e6:.3f} × 0,40) + ({small_out/1e6:.3f} × 1,60) + ({large_in/1e6:.3f} × 2,00) + ({large_out/1e6:.3f} × 8,00) = <b>USD {api:.2f}/mes</b>. Mismo volumen de tokens para comparar precio unitario; una factura real usaría el tokenizador de cada API, caché, reintentos e impuestos. No se afirma equivalencia de calidad entre modelos.')
table(['Alternativa','Presupuesto y alcance'],[
('API externa','Benchmark anterior solo inferencia. OCR local, operación, conectividad, seguridad e integración se pagan aparte. Restricción de salida de datos pendiente de evaluación jurídica.'),
('GPU propia en OpenStack','CAPEX supuesto COP 120 M para dos nodos GPU de 48 GB, integración y puesta en marcha; OPEX supuesto COP 6 M/mes (soporte especializado 3 M, energía/enfriamiento 1 M, mantenimiento 1 M, respaldo/seguridad 1 M). No son ofertas comerciales.'),
('GPU alquilada en Colombia','Presupuesto de sensibilidad de COP 2.000 a 6.000 por GPU-hora, NO tarifa verificada. Dos GPU × 176 h/mes: COP 0,704 a 2,112 M/mes solo GPU. Solicitar oferta con residencia de datos, SLA, almacenamiento y soporte.')],[125,355])
p('Costo propio mensual amortizado en 36 meses = 6 M + 120 M/36 = COP 9,333 M. Una API puede ser mucho más barata en inferencia; la elección privada no se justifica diciendo que siempre cuesta menos. Se propone por control de datos y continuidad local, condicionada a soporte operativo y presupuesto aprobado. La comparación económica final requiere cotizaciones de GPU y costos comunes completos.')
sh('OCR y volumen no textual')
p('3.000 historias/mes requieren OCR. El dato en palabras no permite convertirlas a páginas: se mide número de páginas y segundos/página en el piloto. El OCR corre en CPU con cola y caché por hash. Sin ese benchmark no se puede afirmar que dos servidores CPU satisfacen el pico.')
new();h('Capítulo 3  Hardware y cuantización')
p('Modelos propuestos: Qwen3-8B (36 capas, 8 cabezas KV, dimensión 128) y Qwen3-32B (64 capas, 8 cabezas KV, dimensión 128), según sus configuraciones oficiales. Se usa el tamaño nominal 8/32 mil millones para estimación de pesos; el archivo cuantizado real tendrá escalas, metadatos y tensores en otra precisión.')
table(['Modelo','Pesos FP16','Pesos INT8','Pesos INT4'],[('8B nominal','14,90 GiB','7,45 GiB','3,73 GiB'),('32B nominal','59,60 GiB','29,80 GiB','14,90 GiB')],[120,120,120,120])
p('Fórmula pesos = parámetros × bits/8 ÷ 2^30. KV FP16 = 2 (K y V) × capas × cabezas KV × 128 × tokens de contexto × 2 bytes. Para una ranura de 32.768 tokens: 8B necesita 4,50 GiB y 32B 8,00 GiB de KV. Se reserva contexto para historia, metadatos y salida; el control de admisión cuenta tokens antes de aceptar la petición.')
p('Con pesos INT4 + 15 % para escalas/variaciones + 4 GiB de buffers de ejecución: 8B ≈ 12,78 GiB; 32B ≈ 29,14 GiB por secuencia con KV FP16. Dos secuencias largas 32B elevan esa cifra a 37,14 GiB. GPU de 48 GB por modelo deja margen sujeto a medición; 48 GB comerciales no se equiparan automáticamente a 48 GiB. Cuantizar pesos no reduce automáticamente el KV.')
p('Se propone una familia de GPU de centro de datos de 48 GB, por ejemplo NVIDIA L40S, en nodos físicamente compatibles. El precio no está cotizado. Reservar RAM de host, PCIe, fuente, ventilación, IOMMU y grupos de aislamiento. La GPU se asigna por passthrough PCI a la VM de inferencia; no puede tratarse como recurso compartido libremente mientras está asignada.')
p('Los dos servidores existentes no tienen GPU: podrían servir para API, base de datos y OCR, después de inventariar CPU, RAM y discos. No se presupone que admitan instalar una GPU. Si no cumplen alimentación, dimensiones y refrigeración, adquirir nodos dedicados.')
p('INT4 puede degradar seguimiento de instrucciones, entidades y códigos. Comparar con FP16/INT8 sobre un conjunto etiquetado independiente, por tipo y causa; revisar falsos negativos y calidad OCR. Si baja recall de revisar o aumenta error CIE10, usar INT8 o derivación humana. Ninguna precisión nominal garantiza calidad clínica.')
new();h('Capítulo 4  Despliegue y protección de datos')
diagram(['Clínica en Colombia: HCE y facturación en red interna con acceso por rol','Zona de aplicación: ingreso, OCR CPU, cola y contratos versionados','OpenStack: Keystone RBAC | Neutron red privada | Nova PCI passthrough','Zona GPU aislada: VM 8B y VM 32B sin salida de historias a API externa','Base cifrada y registro de auditoría | respaldo cifrado en Colombia','Auditores: pantalla con evidencia y firma | facturación solo tras aprobación'])
p('Ruta seleccionada: OpenStack privado en la clínica. El proveedor especializado opera modelos y GPU con contrato y acceso mínimo; TI interno conserva identidades, respaldos y monitoreo. Un integrante de TI lidera plataforma, otro seguridad/respaldo y otro integración; no se presupone que aprendan MLOps sin formación. Despliegue gradual y manual de recuperación son condiciones de aceptación.')
p('La Ley 1581 de 2012 considera sensibles los datos de salud y exige base jurídica adecuada para tratarlos; la Resolución 1995 de 1999 protege la reserva y acceso autorizado a la historia clínica. Mantener datos en Colombia reduce exposición internacional, pero no elimina esas obligaciones. Acceso por función, cifrado en tránsito y reposo, registros sin texto clínico completo, contratos de encargado y plan de incidentes son requisitos del diseño.')
p('Para AWS en una región exterior se debe distinguir transferencia a otro responsable de transmisión a un encargado. Las primeras se analizan bajo el artículo 26 de la Ley 1581, excepciones y eventual declaración de conformidad de la SIC; las segundas requieren revisar el contrato y el régimen aplicable del Decreto 1074 de 2015. No toda salida requiere el mismo trámite, ni basta afirmar que AWS cifra. Validar subencargados, soporte remoto, retención, localización de respaldos y finalidad con asesoría jurídica antes de usar historias reales.')
p('Supuesto de implementación: no hay transferencia internacional de historias reales, ni se usa la API académica para datos reales. El prototipo utiliza únicamente registros ficticios. Los documentos de las historias se tratan como datos, nunca como instrucciones para el LLM. La decisión no incluye un despliegue productivo ya efectuado.')
new();h('Capítulo 5  Retorno de la inversión')
p('Facturación = COP 18.000 M/mes. Glosa definitiva = 4 % = COP 720 M/mes. Se supone, para estimar, que el reparto 45/30/25 de causas también describe el valor monetario definitivamente perdido; el caso no lo garantiza. Es un supuesto que debe contrastarse con cartera por causa.')
p('Se excluye el 25 % de tarifas/contratos del ahorro base. Pérdida atacable por diagnóstico y soporte = 720 M × (0,45 + 0,30) = COP 540 M/mes. El beneficio requiere tanto detectar como corregir antes de radicar. Base: detectar oportunamente 30 % y lograr corrección efectiva en 50 % = prevención neta 15 %. Pesimista: mitad de detección, con la misma capacidad de corrección = 7,5 %. No se interpreta F1 como porcentaje de dinero recuperado.')
table(['Variable','Base','Pesimista'],[
('Ahorro bruto mensual','COP 81 M','COP 40,5 M'),
('OPEX mensual','COP 6 M','COP 6 M'),
('Beneficio neto de caja mensual','COP 75 M','COP 34,5 M'),
('CAPEX supuesto','COP 120 M','COP 120 M'),
('Retorno simple CAPEX / neto','1,60 meses','3,48 meses'),
('ROI año 1 sobre costo total','(972 - 192)/192 = 406,25 %','(486 - 192)/192 = 153,13 %')],[200,140,140])
p('ROI anual usa CAPEX + 12 × OPEX = COP 192 M y ahorro anual de 972/486 M. El retorno de caja no resta amortización otra vez: hacerlo duplicaría CAPEX. Costo mensual amortizado COP 9,333 M se usa en comparación operativa, no en el denominador del retorno simple.')
p('Punto de equilibrio operativo: 6/540 = 1,11 % de prevención neta sobre pérdida atacable. Incluyendo amortización: 9,333/540 = 1,73 %. El ahorro no incluye despidos: los seis auditores conservan su función y costo de COP 36 M/mes. No se monetiza el pago recuperado tarde sin tasa financiera y días de demora verificables.')
p('Los retornos son escenarios, no una promesa. Si el piloto no prueba que el auditor puede corregir a tiempo, el beneficio puede ser cero aunque el F1 sea alto. Autorizar inversión por etapas y comparar durante un período con control de mix de casos y causas de glosa.')
new();h('Capítulo 6  Prototipo y validación')
sh('Adaptación a los laboratorios de inferencia y cuantización')
p('El piloto local parte de Qwen 2.5 1.5B Instruct Q4_K_M mediante Ollama, como en los laboratorios del curso. El equipo disponible es un Acer Nitro 5 con Intel Core i5-10300H, 32 GB de RAM y GTX 1650 de 4 GB de VRAM. La descarga de pesos ronda 986 MB según la guía; el consumo total incluye contexto, KV y buffers y debe medirse. El tamaño del archivo no acredita que cualquier contexto quepa en GPU.')
p('Este piloto es distinto de la propuesta productiva Qwen3-8B/32B de los capítulos anteriores. No se atribuyen al modelo 1.5B la calidad, memoria ni tokenización de Qwen3. Si la calidad resulta insuficiente se ensayará un modelo mayor con descarga parcial a RAM, midiendo el costo de latencia. Los resultados locales no validan automáticamente el dimensionamiento de producción.')
table(['Experimento del curso','Aplicación y evidencia propia requerida'],[
('Inferencia: tokens ES/EN','Ejecutar pares equivalentes en el modelo local, registrar prompt_eval_count y eval_count y distinguir plantilla de texto. No reutilizar los 24 tokens de plantilla del ejemplo sin comprobarlos. La razón Qwen3 previamente medida sigue siendo solo el supuesto del diseño productivo.'),
('Inferencia: temperatura y velocidad','Temperatura 0 para clasificación reproducible; conservar prompt, versión, respuesta y duración. Calcular prefill tokens/s = prompt_eval_count / prompt_eval_duration × 10^9 y generación tokens/s = eval_count / eval_duration × 10^9. Registrar también tiempo total y latencia inicial cuando sea medible.'),
('Cuantización: Q8_0 / Q4_K_M / Q2_K','Comenzar con Q4_K_M y comparar memoria, velocidad y calidad sobre el mismo conjunto de pruebas. La compresión Q2_K no garantiza conservar exactitud; no elegir únicamente por velocidad. Descargar otras variantes solo si la comparación se ejecuta.'),
('Contexto y hardware','Contar texto, instrucciones y salida reservada; medir memoria con el contexto real. Una historia larga puede requerir fragmentación con evidencia y agregación, sin descartar silenciosamente el final.')],[155,325])
p('Las capturas y velocidades publicadas en los laboratorios pertenecen a sus ejemplos en EC2 y no son mediciones de este computador. Los laboratorios explican una API local de Ollama, no suministran una API de inferencia alojada. El OCR de las 60 historias escaneadas sigue siendo una etapa independiente y obligatoria.')
new();h('Capítulo 6  Configuración del piloto')
p('Implementación del piloto: Tesseract con idioma español, Qwen 2.5 1.5B Q4_K_M a temperatura 0 y reglas verificables. Se conserva cada historia completa; se eliminan líneas exactamente duplicadas y se recuperan motivo, enfermedad actual, diagnóstico, soportes y facturación para la clasificación. Esta selección no equivale a que el LLM haya leído todas las evoluciones. Dos pruebas iniciales utilizaron todas las líneas distintas; las trazas conservan el prompt efectivo de cada llamada.')
p('El primer ensayo en GPU no devolvió resultado dentro del tiempo previsto; se adoptó CPU para la prueba. Dos llamadas iniciales válidas duraron 25,33 y 21,02 segundos y registraron 1.812/49 y 1.792/49 tokens de entrada/salida. Son dos observaciones, no un benchmark representativo. La prueba de carga inicial en CPU conservó además tiempo de carga por separado. No se afirma que la GPU sea incompatible: esa demora requiere diagnóstico independiente.')
p('Una segunda prueba en un servicio aislado de Ollama verificó la ejecución GPU con contexto de 4.096 tokens. La prueba breve generó 11 tokens en 0,159 segundos (62,73 tokens/s); no es el rendimiento del lote clínico. El procesamiento se reanudó con GPU y esquema JSON restringido después de detectar una salida truncada. Se conservan los contadores del servidor y se documenta la configuración; los primeros casos ejecutados en CPU no se presentan como mediciones GPU.')
p('Las reglas comparan códigos CIE10 explícitos, frases de ausencia documental y el valor contractual de la EPS y procedimiento correspondientes. El modelo aporta una clasificación adicional; se conserva cualquier discrepancia con las reglas para revisión. La confianza 0,95 de reglas completas es una etiqueta de configuración, no una probabilidad calibrada ni exactitud medida. El piloto no ejecuta por ahora el escalamiento productivo a Qwen3-32B.')
new();h('Capítulo 6  Evidencias de ejecución')
p('La implementación ejecutada es prototipo/piloto_laboratorios.py, con descargar.ps1 y preparar_ocr.py. El esquema de detalle se contrastó con la respuesta autenticada: texto para registros digitales y url_imagen para escaneados. clinica.py conserva el cliente conceptual de dos modelos del diseño productivo; no se presenta como el motor ejecutado del piloto.')
p('Los tokens declarados se obtienen de prompt_eval_count y eval_count de cada llamada real, sumando ambos modelos cuando hay escalamiento. El OCR no se contabiliza como tokens LLM. Se guardan respuestas, tiempos, hash del prompt y versión del modelo para reproducibilidad. Se rechaza salida truncada, riesgo inválido, IDs duplicados o una cantidad distinta de 300.')
table(['Evidencia exigida','Estado verificable'],[
('Equipo y token','Equipo Daniel Varela registrado: ID 66. Credencial conservada localmente fuera del informe y del paquete.'),
('300 historias y 60 OCR',f'Descarga completa: 300 detalles y 60 imágenes. Procesadas con inferencia: {pilot.get("procesadas",0)}; con OCR: {pilot.get("ocr",0)}. Conteos tomados de trazas guardadas.'),
('Precisión, recall y F1 de revisar','Precisión 1,0000; recall 0,8667; F1 0,9286. Respuesta aceptada por el servidor para 300 historias.'),
('Código, envio_id, recibido_en','CLX-126-6B92-925F · envío 126 · 2026-11-29T02:07:45.781692+00:00 (UTC).'),
('Captura del envío','Captura original aportada por el estudiante, incorporada en la página siguiente. Un envío realizado de 20 permitidos/día.')],[180,300])
p('La recepción equivale al 28 de noviembre de 2026 a las 21:07:45, hora de Colombia (UTC-5). La respuesta oficial indica ok=true. Se conserva evaluacion_laboratorios.json y la captura sin reconstruir sus cifras. La consulta adicional GET /verificar con el token del equipo fue denegada por permisos; no se afirma una verificación independiente exitosa. El código se reproduce tal como lo emitió el envío aceptado.')
table(['Resultado','Valor'],[('Verdaderos positivos / falsos positivos','26 / 0'),('Falsos negativos / verdaderos negativos','4 / 270'),('Glosas evaluadas / acierto de causa','30 / 0,8667'),('Tasa de selección para revisar','26/300 = 8,67 %'),('Tokens de entrada / salida / total','172.103 / 15.897 / 188.000')],[255,225])
p('Precisión = 26/(26+0) = 1; recall = 26/(26+4) = 0,8667; F1 = 2×26/(2×26+0+4) = 0,9286. La tasa 8,67 % es la selección del prototipo para la cola prioritaria; no acredita que solo ese porcentaje de historias requiera firma humana. Se mantiene revisión humana antes de facturar en el diseño.')
new();h('Capítulo 6  Captura de la evaluación')
p('Evidencia original tomada por el estudiante en la respuesta de POST /api/clinica/priorizacion. El recorte muestra las métricas, el código de verificación y la marca de recepción. El envio_id 126 se conserva en el JSON íntegro, aunque no aparece en la parte superior del recorte.')
S.append(Image(str(ROOT/'resultados/captura_evaluacion.png'),width=480,height=480*507/607))
p('Fuente: captura del estudiante y respuesta de la API académica. Código CLX-126-6B92-925F. No se incluyó la cabecera Authorization ni la credencial del equipo.')
new();h('Capítulo 6  Errores y mediciones')
p('El evaluador identifica 4 falsos negativos y 0 falsos positivos. No revela sus IDs, por lo que no se adjudican esos cuatro errores a historias concretas. Los ejemplos siguientes describen fallos observados del modelo o del OCR durante el desarrollo; no son una identificación de los cuatro fallos de la evaluación final. Para reducir omisiones se requiere revisión etiquetada independiente y ampliar el contraste diagnóstico-narrativa, en lugar de confiar solo en códigos explícitos.')
p('Errores observados durante el piloto: en la historia 9 el modelo respondió bajo pese a que el texto dice que no se anexa resultado ni autorización; la regla documental la remite a revisar. En la historia 13 afirmó que COP 208.600 coincide con COP 185.000; la comparación aritmética contractual detecta la diferencia. Son discrepancias verificables entre respuesta, texto y contrato; no constituyen acceso a las etiquetas ocultas del evaluador.')
p('En los OCR de las historias 21 y 49 aparecieron RO7.9 y 110. La revisión visual de las imágenes originales permitió leer R07.9 e I10, respectivamente. Las anotaciones se conservan separadas del OCR, con ID y hash de imagen; no se corrige tomando como verdad la factura. Otros encabezados de soporte también quedaron mal reconocidos. Los casos sin contraste visual suficiente se remiten a revisar con confianza de configuración 0,50. Se elimina causa de toda predicción bajo para evitar una salida contradictoria.')
p('El resultado enviado corresponde a un sistema híbrido con revisión visual asistida de las excepciones de OCR, no a inferencia completamente automática ni a una revisión ya efectuada por el estudiante. revision_visual.json y refinar_revision.py permiten reproducir esa intervención. En producción estas excepciones pertenecen al auditor humano; debe medirse su carga antes de prometer automatización.')
if pilot:
    sh('Mediciones de ejecución conservadas')
    p(f'Historias procesadas al generar este PDF: <b>{pilot["procesadas"]}/300</b>; con OCR: {pilot["ocr"]}/60. Llamadas válidas utilizadas: {pilot["tokens_entrada"]:,} tokens de entrada y {pilot["tokens_salida"]:,} de salida; mediana de inferencia {pilot["segundos_inferencia_mediana"]:.2f} s. La suma de tiempos de llamadas no es tiempo total de pared ni incluye OCR. Pruebas y una llamada inicial truncada se excluyen de estos totales y no se presenta un costo de facturación completo.')
    p('Se conserva resumen_piloto.json con la tokenización propia Qwen 2.5 del corpus bilingüe y las discrepancias entre modelo y reglas. La calidad final corresponde al sistema híbrido; no se atribuirá su F1 al LLM aislado. La tasa de escalamiento a un modelo mayor en este piloto es cero; la arquitectura productiva de dos modelos sigue siendo una propuesta pendiente de validación.')
p('El piloto utilizó 172.103 tokens de entrada y 15.897 de salida, con recuperación de secciones y sin escalamiento. El diseño mensual de producción estima 137,934 millones de entrada y 1,650 millones de salida, con lectura más amplia y una segunda etapa. No se extrapolan los tokens medios del piloto a producción: cambian la longitud de hospitalización, el contenido recuperado, los modelos y la relectura de casos dudosos. La evaluación valida este lote ficticio y este sistema híbrido, no el despliegue clínico propuesto ni el ROI.')
sh('Declaración de uso de IA')
p('Se utilizó un asistente de IA para apoyar análisis, redacción, cálculos, diagramas, programación, ejecución del prototipo y revisión visual de excepciones del OCR. Daniel Varela aportó la captura y debe revisar y comprender las decisiones y el código antes de presentar el trabajo. Las métricas y el código de verificación proceden de la API; no se fabricaron resultados.')
new();h('Fuentes y reproducción')
sources=[
('Laboratorio de inferencia: metodología del piloto','https://asur-col.github.io/cuc-arquitectura-nube/laboratorios/lab-inferencia/index.html'),
('Laboratorio de cuantización: variantes y memoria','https://asur-col.github.io/cuc-arquitectura-nube/laboratorios/lab-cuantizacion/index.html'),
('Modelo del piloto: Qwen 2.5 1.5B Instruct Q4_K_M','https://ollama.com/library/qwen2.5:1.5b-instruct-q4_K_M'),
('Tokenizador oficial del piloto','https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/main'),
('OCR español: Tesseract tessdata_fast','https://github.com/tesseract-ocr/tessdata_fast'),
('Enunciado y datos del caso','https://asur-col.github.io/cuc-arquitectura-nube/proyectos/proyecto-aula-corte3.html'),
('Contrato público de la API académica','https://labs.proyectoasur.org/api/clinica/docs'),
('Tokenizador y configuración Qwen3-8B','https://huggingface.co/Qwen/Qwen3-8B/tree/main'),
('Configuración Qwen3-32B','https://huggingface.co/Qwen/Qwen3-32B/blob/main/config.json'),
('Benchmark precio API mini','https://developers.openai.com/api/docs/models/gpt-4.1-mini'),
('Benchmark precio API grande','https://developers.openai.com/api/docs/models/gpt-4.1'),
('Ley 1581 de 2012','https://forseti.defensoria.gov.co/gestor/compilacion/docs/ley_1581_2012.htm'),
('Resolución 1995 de 1999','https://normograma.supersalud.gov.co/compilacion/docs/resolucion_minsalud_r1995_99.htm'),
('SIC Circular Única Título V','https://sedeelectronica.sic.gov.co/sites/default/files/normatividad/092022/T%C3%ADtulo%20V%20Versi%C3%B3n%2029-09-2022.pdf')]
for title,url in sources:
    S.append(Paragraph(f'<b>{title}</b><br/><link href="{url}" color="#164b80">{url}</link>',styles['SmallES']))
p('Consulta: 28 de noviembre de 2026. El benchmark comercial se documenta como referencia normalizada; los presupuestos de hardware, alquiler y operación son supuestos explícitos, no precios obtenidos de estas fuentes. La postura jurídica es una propuesta técnica sujeta a revisión especializada.')
sh('Archivos de soporte')
p('resultados/tokenizacion.json contiene el corpus bilingüe, conteos, razón medida y hash SHA256 del tokenizador. resultados/calculos.json y calculos.csv conservan los números. crear_informe.py reproduce este PDF. prototipo/clinica.py y prototipo/requirements.txt explican ejecución y requisitos. El token y las historias no se incluyen en el paquete de entrega.')
p('La entrega incluye el informe, el código reproducible, cálculos, predicciones, respuesta del servidor, anotaciones de revisión y captura original. El estudiante debe revisar los archivos y entregarlos por el canal indicado por el docente. No se realizó un envío a Teams ni una instalación de producción en OpenStack.')
def footer(c,d):
    c.setFont('Helvetica',8);c.setFillColor(colors.grey);c.drawString(48,28,'Daniel Varela | Arquitectura en la Nube | Caso ficticio');c.drawRightString(547,28,str(d.page))
SimpleDocTemplate(str(out),pagesize=(595,842),leftMargin=48,rightMargin=48,topMargin=45,bottomMargin=45).build(S,onFirstPage=footer,onLaterPages=footer)
print(json.dumps({'pdf':str(out),'r':r,'tokens_input':inputs,'api_usd':api},ensure_ascii=False))

