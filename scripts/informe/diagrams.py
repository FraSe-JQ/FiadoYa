"""Diagramas del capítulo: SVG editable y PNG a 3x, sin generar evidencias ficticias."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import html, json, textwrap, math

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/diagramas/capitulo6';OUT.mkdir(parents=True,exist_ok=True)
FONT='C:/Windows/Fonts/arial.ttf';BOLD='C:/Windows/Fonts/arialbd.ttf'

class Diagram:
    def __init__(self,name,w=1000,h=620):
        self.name=name;self.w=w;self.h=h;self.scale=3
        self.image=Image.new('RGB',(w*3,h*3),'white');self.draw=ImageDraw.Draw(self.image)
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*3}" height="{h*3}" viewBox="0 0 {w} {h}">','<rect width="100%" height="100%" fill="white"/>']
        self.model={'width':w,'height':h,'nodes':[],'edges':[]}
    def rect(self,x,y,w,h,fill='#F5F7FA',stroke='#596778',dash=False):
        self.draw.rectangle((x*3,y*3,(x+w)*3,(y+h)*3),fill=fill,outline=stroke,width=3)
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1"'+(' stroke-dasharray="7 5"' if dash else '')+'/>')
    def text(self,x,y,text,size=20,bold=False,anchor='middle',color='#17202B'):
        font=ImageFont.truetype(BOLD if bold else FONT,size*3)
        for i,line in enumerate(str(text).split('\n')):
            yy=y+i*(size+6);width=self.draw.textlength(line,font=font)
            xx=x*3-(width/2 if anchor=='middle' else 0)
            self.draw.text((xx,yy*3),line,font=font,fill=color,stroke_width=0)
            self.svg.append(f'<text x="{x}" y="{yy+size}" text-anchor="{anchor}" font-family="Arial" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{html.escape(line)}</text>')
    def node(self,key,x,y,w,h,title,body='',size=19):
        self.rect(x,y,w,h);self.rect(x,y,w,38,fill='#E7EDF4')
        self.text(x+w/2,y+7,title,size=20,bold=True)
        if body:self.text(x+14,y+48,body,size=size,anchor='start')
        self.model['nodes'].append({'id':key,'x':x,'y':y,'width':w,'height':h,'title':title,'body':body})
        return (x,y,w,h)
    def edge(self,points,label='',label_at=None,dash=False,size=17):
        pts=[(int(x*3),int(y*3)) for x,y in points]
        self.draw.line(pts,fill='#35485F',width=4,joint='curve')
        x,y=pts[-1];px,py=pts[-2];a=math.atan2(y-py,x-px)
        tri=[(x,y),(int(x-25*math.cos(a-.45)),int(y-25*math.sin(a-.45))),(int(x-25*math.cos(a+.45)),int(y-25*math.sin(a+.45)))]
        self.draw.polygon(tri,fill='#35485F')
        self.svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+'" fill="none" stroke="#35485F" stroke-width="1.4"'+(' stroke-dasharray="6 4"' if dash else '')+'/>')
        self.svg.append('<polygon points="'+' '.join(f'{x/3},{y/3}' for x,y in tri)+'" fill="#35485F"/>')
        if label:
            lx,ly=label_at or points[len(points)//2]
            font=ImageFont.truetype(FONT,size*3);tw=self.draw.textlength(label,font=font)/3
            self.rect(lx-tw/2-3,ly,tw+6,size+5,fill='white',stroke='white')
            self.text(lx,ly,label,size=size)
        self.model['edges'].append({'points':points,'label':label})
    def save(self):
        self.svg.append('</svg>');(OUT/(self.name+'.svg')).write_text('\n'.join(self.svg),encoding='utf-8')
        self.image.save(OUT/(self.name+'.png'),dpi=(300,300));(OUT/(self.name+'.json')).write_text(json.dumps(self.model,ensure_ascii=False,indent=2),encoding='utf-8')

def architecture():
    d=Diagram('arquitectura-general',1000,570)
    d.node('user',30,35,265,125,'Usuarios','Plataforma / comercio\nCliente autorizado')
    d.node('browser',365,35,595,125,'Dispositivo del usuario','Navegador web: ejecuta Angular y presenta la interfaz')
    d.node('nginx',30,270,265,180,'Nginx','Archivos estáticos\nProxy inverso\nPuerto interno 80')
    d.node('api',365,270,275,180,'API Spring Boot','REST / seguridad\nOperaciones del crédito\nMotor financiero Java')
    d.node('db',710,270,250,180,'MySQL 8.4.7','Historial financiero\nTransacciones InnoDB\nVolumen persistente')
    d.edge([(295,95),(365,95)],'Interactúa',(330,65))
    d.edge([(500,160),(500,210),(160,210),(160,270)],'HTTP local / HTTPS mediante túnel temporal',(450,180))
    d.edge([(295,350),(365,350)],'JSON',(330,318))
    d.edge([(640,350),(710,350)],'JDBC',(675,318))
    d.text(500,500,'Las respuestas regresan por el mismo recorrido; el navegador no accede a MySQL.',size=20)
    d.save()
    d=Diagram('c4-contenedores',1000,660)
    d.rect(20,20,960,600,fill='white',dash=True);d.text(500,28,'Límite del sistema FiadoYa',size=21,bold=True)
    d.node('spa',60,100,390,160,'Aplicación de página única','[Contenedor lógico: Angular 21]\nEjecutado en el navegador\nFormularios y presentación')
    d.node('nginx',550,100,390,160,'Servidor web y proxy','[Contenedor: Nginx]\nEntrega HTML, CSS y JavaScript\nReenvía solicitudes /api')
    d.node('api',550,400,390,165,'Aplicación del servidor','[Contenedor: Java 21 / Spring Boot]\nAutorización, reglas y persistencia\nAPI monolítica modular')
    d.node('db',60,400,390,165,'Almacén relacional','[Contenedor: MySQL 8.4.7]\nUsuarios, cuentas, compras y pagos\nHistorial y estados de cuenta')
    d.edge([(550,170),(450,170)],'Estáticos',(500,140))
    d.edge([(450,225),(550,225)],'REST/JSON',(500,195))
    d.edge([(745,260),(745,400)],'HTTP / JSON y cookies',(745,315))
    d.edge([(550,485),(450,485)],'JDBC',(500,450))
    d.save()
    d=Diagram('despliegue-real',1000,700)
    d.node('client',30,30,290,120,'Equipo cliente','Navegador de escritorio o móvil')
    d.node('cf',595,30,360,120,'Cloudflare Tunnel','Acceso HTTPS temporal verificado\nNo constituye una VM de producción')
    d.rect(30,230,925,410,fill='white',dash=True);d.text(495,242,'Equipo Windows con Docker Desktop (entorno ejecutado)',size=21,bold=True)
    d.node('front',65,330,240,165,'frontend','Nginx :80\n127.0.0.1:4200 → 80\nRed web')
    d.node('back',370,330,240,165,'backend','Spring Boot :8080\nSin puerto publicado\nRed web + database')
    d.node('mysql',675,330,240,165,'mysql','MySQL :3306\nSin puerto publicado\nRed database interna')
    d.node('volume',675,545,240,70,'mysql_data','',size=18)
    d.edge([(175,150),(175,330)],'HTTP local',(170,185))
    d.edge([(320,90),(595,90)],'HTTPS',(450,55))
    d.edge([(775,150),(775,205),(270,205),(270,330)],'Túnel hacia localhost:4200',(545,175))
    d.edge([(305,405),(370,405)],'HTTP',(337,373));d.edge([(610,405),(675,405)],'JDBC',(642,373))
    d.edge([(795,495),(795,545)])
    d.save()

def sequence(name,participants,messages,w=1100):
    h=120+len(messages)*48;d=Diagram(name,w,h);margin=85;xs=[margin+i*(w-2*margin)/(len(participants)-1) for i in range(len(participants))]
    for x,title in zip(xs,participants):
        d.rect(x-80,10,160,75,fill='#E7EDF4')
        heading_size=18
        while max(d.draw.textlength(line,font=ImageFont.truetype(BOLD,heading_size*3))/3 for line in title.split('\n'))>148:
            heading_size-=1
        d.text(x,22,title,heading_size,bold=True)
        d.draw.line((int(x*3),85*3,int(x*3),(h-25)*3),fill='#B1BBC8',width=3)
        d.svg.append(f'<line x1="{x}" y1="85" x2="{x}" y2="{h-25}" stroke="#B1BBC8" stroke-dasharray="5 5"/>')
    for n,(start,end,label) in enumerate(messages):
        y=110+n*48
        if start==end:
            x=xs[start];d.edge([(x,y),(x+65,y),(x+65,y+18),(x,y+18)])
            d.text(x-10,y-27,label,17,anchor='start')
        else:
            d.edge([(xs[start],y),(xs[end],y)])
            d.text((xs[start]+xs[end])/2,y-30,label,18)
    d.save()
    mmd='sequenceDiagram\n'+'\n'.join(f' participant P{i} as {p.replace(chr(10)," ")}' for i,p in enumerate(participants))+'\n'
    for a,b,l in messages:mmd+=f' P{a}->>P{b}: {l}\n'
    (OUT/(name+'.mmd')).write_text(mmd,encoding='utf-8')

def er():
    groups=[('Identidad y comercios',['users','auth_sessions','stores','store_memberships','customers']),('Crédito y ventas',['credit_accounts','credit_terms','products','purchases','purchase_items','payment_obligations']),('Pagos e históricos',['payments','payment_allocations','billing_cycles','audit_logs']),('Soporte y política',['support_tickets','help_articles','interest_rate_limits'])]
    d=Diagram('er-general',1000,590)
    for (title,tables),(x,y,w,h) in zip(groups,[(35,25,430,240),(535,25,430,270),(35,335,430,220),(535,365,430,190)]):
        d.node(title,x,y,w,h,title,'\n'.join(tables),size=21)
    d.edge([(465,155),(535,155)],'FK',(500,125));d.edge([(750,295),(750,330),(250,330),(250,335)])
    d.text(720,305,'Compras → obligaciones → pagos',size=18)
    d.save()
    d=Diagram('er-identidad',1000,650)
    d.node('users',25,25,280,165,'users','PK id\nemail (UK), role\npassword_hash, active')
    d.node('sessions',360,25,280,165,'auth_sessions','PK id; FK user_id\ntoken_id (UK)\nexpires_at, revoked')
    d.node('membership',360,270,280,170,'store_memberships','PK id\nFK store_id; FK user_id\nUK (store_id, user_id)')
    d.node('stores',695,270,280,170,'stores','PK id\nname, business_type\naddress, phone, active')
    d.node('customer',25,435,280,185,'customers','PK id; FK store_id\nFK user_id (opcional)\ndocument_type, document_number\nnombres, consentimiento',size=17)
    d.edge([(305,100),(360,100)],'1 : N',(333,66));d.edge([(305,145),(330,145),(330,350),(360,350)],'1 : N',(335,220))
    d.edge([(695,350),(640,350)],'1 : N',(668,315));d.edge([(165,190),(165,435)],'0..1 usuario por cliente',(155,305))
    d.edge([(835,440),(835,530),(305,530)],'1 tienda : N clientes',(590,495));d.save()
    d=Diagram('er-credito-ventas',1000,650)
    d.node('accounts',25,25,280,185,'credit_accounts','PK id; FK store_id\nFK customer_id (UK)\ncurrency, used\n0..1 cuenta por cliente',size=18)
    d.node('terms',360,25,280,185,'credit_terms','PK id; FK account_id\ncredit_limit, max_months\ncutoff_day/time, payment_day\ntasas y capitalización',size=18)
    d.node('products',695,25,280,185,'products','PK id; FK store_id\ncode, currency, mode\ncash_price, credit_price\nimage_url, active',size=18)
    d.node('purchases',25,350,280,220,'purchases','PK id; FK account_id, store_id\nFK actor_id → users\nfinanced, capitalized\ngrace_interest, period_zero\ncutoff, terms_json',size=17)
    d.node('items',360,350,280,220,'purchase_items','PK id; FK purchase_id\nFK product_id\nquantity, product_name\ncash_price, credit_price\nunit_price, subtotal',size=18)
    d.node('obligations',695,350,280,220,'payment_obligations','PK id; FK purchase_id\nFK account_id, store_id\nnumber, due_date, paid\nopening, interest, principal\namount, closing',size=17)
    d.edge([(305,105),(360,105)],'1 : N',(332,72));d.edge([(165,210),(165,350)],'1 : N',(165,265))
    d.edge([(305,455),(360,455)],'1 : N',(333,420));d.edge([(835,210),(835,270),(500,270),(500,350)],'1 producto : N ítems',(635,236))
    d.edge([(165,570),(165,612),(835,612),(835,570)],'1 compra : N obligaciones',(500,580));d.save()
    d=Diagram('er-pagos-historicos',1000,610)
    d.node('accounts',25,25,280,160,'credit_accounts','PK id\nFK customer_id, store_id\nused: capital pendiente')
    d.node('payment',360,25,280,195,'payments','PK id; FK account_id, store_id\nFK actor_id → users\npaid_at, received, method\npenalty, interest, principal\nremaining_capital',size=17)
    d.node('allocation',695,25,280,195,'payment_allocations','PK id; FK payment_id\nFK obligation_id (UK)\npenalty, interest, principal\n0..1 pago por obligación',size=17)
    d.node('cycles',25,355,280,180,'billing_cycles','PK id; FK account_id, store_id\ncutoff, generated_at\nsnapshot_json\nUK (account_id, cutoff)',size=17)
    d.node('audit',360,355,280,180,'audit_logs','PK id\nFK actor_id → users\nFK store_id → stores\naction, resource, occurred_at',size=17)
    d.node('obligations',695,355,280,180,'payment_obligations','PK id\nFK purchase_id, account_id\ndue_date, amount\nprincipal, interest, paid',size=18)
    d.edge([(305,105),(360,105)],'1 : N',(333,74));d.edge([(640,105),(695,105)],'1 : N',(668,74))
    d.edge([(165,185),(165,355)],'1 : N',(165,255));d.edge([(835,355),(835,220)],'1 : 0..1',(835,275));d.save()
    d=Diagram('er-soporte-politica',1000,390)
    d.node('users',30,25,275,130,'users','PK id\nUsuario solicitante')
    d.node('tickets',380,25,580,130,'support_tickets','PK id; FK user_id → users\nsubject, message, created_at')
    d.node('help',30,230,420,135,'help_articles','PK id; title, content\nSin clave foránea declarada')
    d.node('limits',540,230,420,135,'interest_rate_limits','PK id; currency, kind, max_tea_percent\nvalid_from, valid_until, source',size=18)
    d.edge([(305,90),(380,90)],'1 : N',(342,55));d.save()

def components():
    d=Diagram('componentes-frontend',1000,615)
    d.node('root',310,20,380,130,'AppComponent','Estado de sesión, comercio y vista\nPlantilla con control de flujo')
    for x,title,body in [(20,'AuthComponent','Registro e inicio de sesión'),(355,'PointOfSaleComponent','Simulación y confirmación'),(690,'AccountComponent','Consulta y pago completo')]:d.node(title,x,235,290,115,title,body,size=17)
    for x in [165,500,835]:d.edge([(500,150),(500,190),(x,190),(x,235)])
    d.node('shared',20,455,290,120,'Editor / Field','Formularios y ayuda reutilizable',size=17)
    d.node('yield',355,455,290,120,'YieldComponent','Rendimiento contractual',size=18)
    d.node('http',690,455,290,120,'ApiService','HttpClient / REST JSON\nCookies + cabecera CSRF',size=18)
    d.edge([(835,350),(835,455)],'HTTP',(835,392));d.edge([(645,515),(690,515)]);d.edge([(355,515),(310,515)],'Reutiliza',(333,415))
    d.text(500,596,'La navegación se implementa con page y navigate(); no hay configuración de Angular Router.',size=17)
    d.save()
    d=Diagram('componentes-backend',1000,720)
    d.node('api',25,25,950,115,'Exposición HTTP','Auth / Store / Customer / Product / Sales / Account / Payment / Dashboard / Report / Support',size=17)
    d.node('access',25,240,285,145,'IAM y acceso','SecurityConfig, AuthController\nAccess, Bootstrap\nJWT, sesiones, membresías',size=17)
    d.node('application',360,240,285,145,'Aplicación','SalesService, PaymentService\nCreditService, CycleService\nOperationalClock',size=17)
    d.node('finance',695,240,280,145,'Dominio financiero','FinancialCalculationService\nCalculadores puros\nBigDecimal / big-math',size=17)
    for x in [165,500]:d.edge([(500,140),(500,190),(x,190),(x,240)])
    d.edge([(645,312),(695,312)])
    d.node('repository',25,495,620,130,'Persistencia compartida','Data: EntityManager / JPQL / bloqueo pesimista\nModel: 18 entidades JPA estáticas anidadas',size=18)
    d.node('db',695,495,280,130,'MySQL','Flyway V1 y V2\nInnoDB / READ_COMMITTED',size=17)
    d.edge([(500,385),(500,495)]);d.edge([(165,385),(165,495)]);d.edge([(645,555),(695,555)],'JDBC',(670,520))
    d.text(500,663,'Los calculadores no dependen de Spring MVC ni de la persistencia.',size=20)
    d.save()

if __name__=='__main__':
    architecture();er();components()
    sequence('secuencia-autenticacion',['Navegador\nAngular','API / Security','AuthController','Data / JPA','MySQL'],[
        (0,1,'GET /api/auth/csrf'),(1,0,'Token CSRF y cookie XSRF-TOKEN'),(0,2,'POST /auth/login + CSRF'),(2,3,'Buscar usuario por correo'),(3,4,'SELECT users'),(4,3,'Fila de usuario'),(3,2,'Usuario y hash almacenado'),(2,3,'Registrar sesión tras BCrypt.matches'),(3,4,'INSERT auth_sessions / audit_logs'),(2,0,'JWT en cookie HttpOnly; expira en 1 hora'),(0,1,'GET /auth/me + cookie'),(1,3,'Validar token, sesión activa y usuario'),(1,0,'Identidad y tiendas administradas')])
    sequence('secuencia-compra',['PointOfSale\nApiService','SalesController','SalesService','Motor financiero','Data / MySQL'],[
        (0,1,'POST /stores/{storeId}/sales + clave'),(1,2,'purchase(storeId, sale, key)'),(2,4,'Autorizar, bloquear y refrescar cuenta'),(2,4,'Comprobar clave y condiciones vigentes'),(2,2,'Validar productos, moneda y modalidad'),(2,3,'calculate(P, fecha, terms, mode, n)'),(3,2,'Gracia, capital y cronograma'),(2,2,'Comprobar límite de crédito y tasas'),(2,4,'Guardar compra y condiciones históricas'),(2,4,'Guardar ítems y obligaciones'),(2,4,'Actualizar usado y auditoría; COMMIT'),(1,0,'Compra registrada con ID')])
    sequence('secuencia-pago',['AccountComponent\nApiService','PaymentController','PaymentService','Calculadores','Data / MySQL'],[
        (0,1,'GET /accounts/{id}/quote'),(1,2,'quote(storeId, accountId)'),(2,4,'Leer obligaciones exigibles e historia'),(2,3,'Mora por obligación vencida'),(1,0,'Liquidación: mora + interés + capital'),(0,1,'POST /payments + clave y recepción'),(1,2,'pay(storeId, input, key)'),(2,4,'Autorizar, bloquear y refrescar cuenta'),(2,2,'Recalcular deuda y exigir importe exacto'),(2,3,'allocate(recibido, mora, interés, capital)'),(2,4,'Pago, asignaciones y obligaciones pagadas'),(2,4,'Reducir usado; auditoría y COMMIT'),(1,0,'ID de pago y capital pendiente')])
    print('Diagramas SVG y PNG generados:',len(list(OUT.glob('*.png'))))
