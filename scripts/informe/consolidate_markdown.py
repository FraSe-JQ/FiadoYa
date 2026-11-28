"""Consolida todos los Markdown mantenidos del producto en un único documento."""
from pathlib import Path
import re,os,json,hashlib
ROOT=Path(__file__).resolve().parents[2]
TARGET=ROOT/'docs/FiadoYa_Documentacion_Consolidada.md'
ORDER=[
('PRODUCT.md','Definición del producto'),('README.md','Producto, instalación y acceso'),
('docs/requerimientos.md','Requerimientos funcionales y restricciones'),
('docs/manual-usuario.md','Manual de usuario'),('DESIGN.md','Diseño de la interfaz'),
('docs/arquitectura.md','Arquitectura implementada'),
('docs/informe/Capitulo_6_FiadoYa.md','Descripción técnica integral: conectividad, base de datos y código'),
('docs/modelo-base-de-datos.md','Diccionario completo de la base de datos'),
('docs/modelo-financiero.md','Modelo financiero'),('docs/pseudocodigo-financiero.md','Pseudocódigo financiero'),
('docs/trazabilidad-operaciones.md','Recorridos completos de compra y pago'),
('docs/decisiones-tecnicas.md','Decisiones técnicas y diferencias con el primer hito'),
('docs/matriz-trazabilidad.md','Matriz de trazabilidad de requisitos'),
('docs/guia-sustentacion-codigo.md','Guía de sustentación del código'),
('docs/informe/Guia_sustentacion_algoritmos.md','Guía detallada de sustentación de algoritmos'),
('docs/guia-demostracion.md','Guía de demostración'),('docs/despliegue.md','Operación y despliegue'),
('infrastructure/README.md','Organización de infraestructura'),
('docs/plan-de-pruebas.md','Plan de pruebas'),('tests/README.md','Organización de pruebas'),
('docs/resultados-pruebas.md','Resultados de pruebas ejecutadas'),
('docs/informe/Evidencias_pendientes.md','Disponibilidad y pendientes de evidencias'),
('docs/informe/Observaciones_para_actualizar_Hito_1.md','Observaciones para actualizar el primer hito'),
('docs/informe/6.1-conectividad.md','Síntesis de conectividad'),
('docs/informe/6.2-base-de-datos.md','Síntesis de base de datos'),
('docs/informe/6.3-codigo-fuente.md','Síntesis de código fuente'),
('PROGRESS.md','Estado del desarrollo y limitaciones'),
('docs/registro-apoyo-ia.md','Registro de apoyo de inteligencia artificial')]
available={p.relative_to(ROOT).as_posix() for folder in [ROOT,ROOT/'docs',ROOT/'infrastructure',ROOT/'tests'] for p in (folder.glob('*.md') if folder!=ROOT/'docs' else folder.rglob('*.md')) if p!=TARGET}
assert available=={path for path,_ in ORDER},(available-{path for path,_ in ORDER},{path for path,_ in ORDER}-available)
anchors={path:f'fuente-{i:02d}' for i,(path,_) in enumerate(ORDER,1)}

intro='''# FiadoYa — Documentación consolidada del producto desarrollado

Este documento reúne íntegramente los Markdown del producto, su arquitectura, implementación, operación y sustentación. Incluye el capítulo técnico completo y los documentos de apoyo. Las síntesis y las guías se conservan porque cumplen funciones diferentes; sus contenidos comunes pueden aparecer en más de una sección.

## Cómo consultar el consolidado

El índice permite saltar a cada documento integrado. El apartado «Descripción técnica integral» contiene la exposición más detallada de conectividad, base de datos y código. Las observaciones del primer hito explican las diferencias entre el diseño inicial y el sistema implementado. Los resultados y versiones corresponden a las verificaciones documentadas el 24 de noviembre de 2026; no representan una nueva ejecución de pruebas ni una comprobación actual del túnel.

Los diagramas Mermaid incluidos a continuación y las secuencias se pueden editar en este mismo archivo. Las figuras académicas PNG/SVG y las capturas reales conservan enlaces relativos al repositorio: para visualizar esas imágenes se debe mantener la carpeta `docs/` junto al archivo. Las arquitecturas y los detalles técnicos también están expresados en texto y Mermaid.

## Panorama del producto

FiadoYa administra crédito comercial multitienda para pequeños establecimientos. Integra registro y autenticación, gestión de comercios, membresías, clientes y catálogo, condiciones crediticias versionadas, venta multiproducto, simulación, cronogramas, pagos, consulta de cuentas, cierres, reportes, rendimiento contractual, CSV, auditoría y soporte almacenado. El administrador de plataforma gestiona la configuración global; el administrador de comercio opera sus tiendas; el cliente consulta sus propias cuentas.

La presentación se ejecuta en Angular 21; Nginx entrega la aplicación y reenvía las solicitudes; Spring Boot sobre Java 21 aplica autorización, transacciones y cálculos; MySQL 8.4.7 conserva las operaciones. El backend es un monolito modular. Los calculadores financieros utilizan BigDecimal y permanecen separados de HTTP y de JPA. Las compras conservan las condiciones pactadas en `terms_json`.

El entorno ejecutado es Docker Desktop local, con acceso temporal mediante Cloudflare Tunnel documentado durante la demostración. La VM Ubuntu es una alternativa preparada. El único puerto publicado por Compose es `127.0.0.1:4200`; el backend y MySQL se comunican por redes internas. No se incluyen inventarios, impuestos, facturación electrónica, cobros bancarios ni integraciones con RENIEC/SUNAT. El flujo de pago liquida exactamente todas las obligaciones exigibles; el prepago es una funcionalidad distinta pendiente.

## Arquitecturas editables dentro del Markdown

### Vista general y contenedores

```mermaid
flowchart LR
  U["Plataforma / administrador de comercio / cliente"] --> B["Navegador: Angular 21"]
  B -->|"REST / JSON; cookies y CSRF"| N["Nginx: estáticos y proxy inverso"]
  N -->|"HTML, CSS y JavaScript"| B
  N -->|"HTTP: red web"| A["API Spring Boot / Java 21"]
  A --> S["Servicios de aplicación y autorización"]
  S --> F["Motor financiero puro / BigDecimal"]
  S --> D["Data / EntityManager / Model"]
  D -->|"JDBC / JPA"| M[("MySQL 8.4.7 / InnoDB")]
  M --- V["Volumen mysql_data"]
```

Angular se ejecuta en el navegador. Nginx, la API y MySQL se ejecutan como servicios de Compose. Los contenedores lógicos de una vista C4 y los contenedores Docker son conceptos diferentes. No existe acceso directo del navegador a MySQL.

### Despliegue local y acceso temporal documentado

```mermaid
flowchart TB
  E["Navegador externo"] -->|HTTPS| CF["Cloudflare: acceso temporal de demostración"]
  CF --> T["cloudflared en el anfitrión"]
  L["Navegador local"] -->|"http://localhost:4200"| P
  T -->|"HTTP localhost:4200"| P
  subgraph HOST["Equipo Windows / Docker Desktop: entorno ejecutado"]
    P["127.0.0.1:4200 → frontend Nginx :80"]
    P -->|"Red web"| API["backend :8080; sin puerto publicado"]
    API -->|"Red database interna"| DB[("mysql :3306; sin puerto publicado")]
    DB --- VOL["mysql_data persistente"]
  end
```

El diagrama describe la configuración documentada; no garantiza que una URL temporal siga disponible. La alternativa de VM Ubuntu se desarrolla en la guía de despliegue, sin presentarla como infraestructura aprovisionada.

### Organización lógica del código

```mermaid
flowchart TB
  APP["AppComponent: sesión, comercio y vista"] --> UI["Auth / PointOfSale / Account / Yield"]
  UI --> SH["Editor / Field / definiciones de formularios"]
  UI --> HTTP["ApiService / HttpClient"]
  HTTP --> CTRL["Controladores REST por contexto"]
  CTRL --> IAM["SecurityConfig / Access: sesión, rol y pertenencia"]
  CTRL --> AS["SalesService / PaymentService / CreditService / CycleService"]
  AS --> FIN["FinancialCalculationService y calculadores puros"]
  AS --> DATA["Data / entidades de Model"]
  IAM --> DATA
  DATA --> MYSQL[("MySQL")]
```

La navegación del frontend utiliza `page` y `navigate`, sin rutas Angular configuradas. Los mantenimientos sencillos incluyen transacciones en controladores; ventas y pagos disponen de servicios de aplicación. No se presupone una arquitectura hexagonal completa ni repositorios JpaRepository por entidad.

'''
parts=[intro]
for name,title in [('modelo-er.mmd','Modelo entidad-relación completo'),('capitulo6/secuencia-autenticacion.mmd','Secuencia de autenticación'),('capitulo6/secuencia-compra.mmd','Secuencia de compra'),('capitulo6/secuencia-pago.mmd','Secuencia de liquidación y pago')]:
    content=(ROOT/'docs/diagramas'/name).read_text(encoding='utf-8-sig')
    parts.append(f'### {title}\n\n```mermaid\n{content.strip()}\n```\n\n')
    if name=='modelo-er.mmd':parts.append('Las relaciones de esta exportación deben interpretarse junto con la columna «Permite NULL» del diccionario y las precisiones de integridad del capítulo técnico; las multiplicidades máximas no convierten todas las FK en obligatorias.\n\n')
parts.append('## Índice de documentación integrada\n\n'+''.join(f'{i}. [{title}](#{anchors[path]})\n' for i,(path,title) in enumerate(ORDER,1))+'\n')

def rewrite_links(text,source):
    def link(match):
        marker,label,target=match.groups()
        if re.match(r'^(?:[a-zA-Z][\w+.-]*:|#|/)',target):return match.group(0)
        clean,sep,fragment=target.partition('#')
        file=(source.parent/clean).resolve()
        try:rel=file.relative_to(ROOT).as_posix()
        except ValueError:return match.group(0)
        if rel in anchors:return f'{marker}[{label}](#{anchors[rel]})'
        new=Path(os.path.relpath(file,TARGET.parent)).as_posix()
        return f'{marker}[{label}]({new}{sep}{fragment})'
    return re.sub(r'(!?)\[([^\]]*)\]\(([^)\s]+)\)',link,text)

sources=[]
for i,(path,title) in enumerate(ORDER,1):
    file=ROOT/path;text=file.read_text(encoding='utf-8-sig')
    sources.append({'file':path,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()})
    text=rewrite_links(text,file)
    # Subordinar encabezados sin alterar comentarios ni código en bloques cercados.
    lines=[];fence=False
    for line in text.splitlines():
        if line.lstrip().startswith('```'):fence=not fence
        if not fence and re.match(r'^#{1,6} ',line):
            match=re.match(r'^(#+) (.*)',line);line='#'*min(6,len(match[1])+2)+' '+match[2]
        lines.append(line)
    parts.append(f'---\n\n<a id="{anchors[path]}"></a>\n\n## {i}. {title}\n\nDocumento integrado: `{path}`.\n\n'+'\n'.join(lines).strip()+'\n\n')
parts.append('---\n\n## Inventario de fuentes consolidadas\n\nSe integraron los '+str(len(sources))+' archivos Markdown del producto disponibles en la raíz, docs, infrastructure y tests. Se excluyen dependencias, compilados, archivos privados y el propio consolidado. Los documentos originales se conservan.\n\n| Fuente | SHA-256 al consolidar |\n|---|---|\n'+''.join(f"| `{s['file']}` | `{s['sha256']}` |\n" for s in sources))
TARGET.write_text(''.join(parts),encoding='utf-8')
output=TARGET.read_text(encoding='utf-8')
assert output.count('```')%2==0
assert len(re.findall(r'<a id="fuente-\d+"',output))==len(sources)
broken=[]
for marker,label,link in re.findall(r'(!?)\[([^\]]*)\]\(([^)\s]+)\)',output):
    if re.match(r'^(?:[a-zA-Z][\w+.-]*:|#|/)',link):continue
    if not (TARGET.parent/link.split('#')[0]).exists():broken.append(link)
assert not broken,broken
print(json.dumps({'archivo':str(TARGET),'fuentes_md':len(sources),'lineas':len(output.splitlines()),'palabras':len(output.split()),'diagramas_mermaid':output.count('```mermaid'),'enlaces_locales_rotos':broken},ensure_ascii=False))
