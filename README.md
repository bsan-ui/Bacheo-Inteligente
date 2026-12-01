# Baches Inteligentes · Alcaldía Xochimilco

Una aplicación web para que las personas reporten baches en su colonia y para que quien atiende la vialidad sepa **cuáles reparar primero**.

Es un prototipo académico: nació como proyecto de Ciencia de Datos para Negocios y busca demostrar cómo los datos pueden ordenar una tarea que normalmente se maneja a ojo.

🔗 **Aplicación en línea:** https://bacheo-inteligente-sluinazezvvnvpbxfdkch7.streamlit.app/ 

---

## ¿Qué problema intenta resolver?

Cuando alguien ve un bache normalmente no sabe a quién avisar, si ya lo reportaron o si alguien va a atenderlo. Del otro lado, quien recibe los reportes tiene una lista larga, sin un orden claro y con muchos casos repetidos.

Baches Inteligentes propone un camino sencillo:

1. La persona reporta el bache en un minuto, **sin dar nombre, teléfono ni correo**.
2. El sistema calcula qué tan urgente es.
3. El equipo operativo ve primero lo más grave, arma su ruta y registra cada avance.
4. La persona puede consultar el estado con su número de folio.

## ¿Qué puedes hacer en la aplicación?

### Si eres ciudadana o ciudadano

- **Reportar un bache.** Eliges la colonia y la calle, indicas qué tan grande y profundo es, el riesgo para quien circula y el tráfico de la zona. Si no encuentras tu calle, puedes escribirla como referencia.
- **Recibir un folio anónimo** con el formato `B-XXXXXXXX`. Con él puedes seguir tu reporte sin identificarte.
- **Evitar duplicados.** Si ya existe un reporte parecido en la misma calle, la aplicación te lo muestra antes de guardar.
- **Consultar tu folio.** Ves el estado, la urgencia, cuatro estimaciones de riesgo y una curva del riesgo a lo largo del día.

### Si formas parte del equipo operativo (panel administrativo)

- **Acceso protegido.** El panel pide usuario y contraseña, que se verifican contra un hash (la contraseña nunca se guarda en texto). Al agotar los intentos permitidos se bloquea temporalmente, y puedes cerrar sesión desde la barra lateral o desde la parte superior del panel.
- **Reportes pendientes:** indicadores generales, cambio rápido de estado y un listado con filtros. La prioridad se muestra con un semáforo de color. Las gráficas y el resumen están en pestañas aparte para no tener que bajar tanto.
- **Ruta para cuadrillas:** ordena las paradas de cada colonia de la más urgente a la menos urgente y permite descargar la ruta en CSV.
- **Inspección y ajuste:** en campo se capturan las medidas reales. La aplicación calcula la mezcla asfáltica, los costales de 25 kg y costos de referencia, y vuelve a calcular la prioridad. La observación técnica es obligatoria.
- **Historial de reparados:** el archivo de lo que ya se atendió.
- **Carga de CSV:** dos opciones separadas, cada una con revisión fila por fila antes de guardar:
  - alta masiva de reportes nuevos (por ejemplo, de jornadas o ventanilla);
  - actualización de la ruta de una cuadrilla sobre folios que ya existen.

## ¿Cómo decide qué es más urgente?

Cada reporte recibe una calificación de **0 a 100** a partir de cuatro datos, cada uno en una escala de 1 a 5:

| Dato | Peso |
|---|---|
| Riesgo vial | 35 % |
| Profundidad | 30 % |
| Tráfico | 20 % |
| Tamaño | 15 % |

Si la descripción indica problemas de drenaje o red hidráulica, se suman 8 puntos. Con eso se asigna un nivel:

| Nivel | Cuándo aplica |
|---|---|
| **Emergencia** | profundidad 5 con riesgo vial 4 o más, o calificación de 85 o más |
| **Prioridad alta** | 70 a 84 |
| **Prioridad media** | 40 a 69 |
| **Prioridad baja** | menos de 40 |

Cada cambio queda guardado: cuándo se reevaluó, quién lo hizo y por qué.

## Estimaciones de riesgo

Además de la urgencia, la aplicación calcula:

- **Riesgo estimado a 72 horas** (3 días).
- **Riesgo de expansión a 30 días.**
- **Probabilidad de incidente entre las 6:00 y las 22:00 h.**
- **Curva de riesgo de 24 horas**, con una subida en la mañana y otra en la tarde.

Algunas se calculan con integración numérica (regla del trapecio). **Son estimaciones paramétricas con fines orientativos y académicos.** No están calibradas con datos de baches ni sirven para predecir un accidente concreto.

Como contexto, se consultó la base municipal ATUS-INEGI 2025: 170 registros en Xochimilco, de los cuales el 80.0 % ocurre entre las 6:00 y las 21:59 h y el 28.2 % involucra motocicleta. Esa base no trae una etiqueta de "bache", así que **no se afirma que los baches causen esos hechos**. Se usa solo como referencia de cuándo hay más exposición en la zona.

## Costos y materiales

En la inspección se estima la mezcla asfáltica con 15 % extra por compactación y merma (densidad de 2,350 kg/m³) y se convierte a costales de 25 kg. También se muestran referencias de costo:

- Bacheo superficial: de $400 a $500 MXN por m² (referencia de $450).
- Alerta de posible daño estructural desde 10 cm de profundidad (criterio SOBSE).
- Referencia de daño vehicular: unos $7,000 MXN.
- Valor esperado ilustrativo de $925 por caso, con la lógica de la NIF C-9.

**Son valores de referencia para apoyar decisiones, no presupuestos oficiales ni cifras contables.**

## Privacidad

La aplicación no pide ni guarda datos personales. Solo se registra información de la vía y el reporte, identificado con un folio anónimo.

## Cómo está organizado el código

```
├── .devcontainer/          # Entorno de desarrollo en contenedor (opcional)
├── app.py                  # La interfaz (Streamlit): portal ciudadano y panel administrativo
├── requirements.txt        # Librerías necesarias
├── database/
│   └── db.py               # Conexión a PostgreSQL o SQLite y creación de tablas
├── models/
│   ├── bache.py            # El reporte y sus validaciones
│   ├── entidades.py        # Filas leídas de la base de datos
│   └── lista_enlazada.py   # Lista enlazada para armar la ruta
├── services/
│   ├── reportes.py         # Crear, consultar, reevaluar y detectar duplicados
│   ├── prioridad.py        # Cálculo de urgencia
│   ├── seguimiento.py      # Estados y bitácora
│   ├── mediciones.py       # Escalas, materiales y costos
│   ├── carga_csv.py        # Cargas y actualizaciones por CSV
│   └── seed.py             # Datos de ejemplo al arrancar
├── analytics/
│   ├── tablas.py           # Tablas con pandas y resúmenes
│   └── prediccion.py       # Estimaciones de riesgo
└── security/
    └── auth.py             # Verificación de acceso con hash (PBKDF2) y política de intentos
```

## Cómo ejecutarla en tu computadora

Necesitas **Python 3.9 o superior**.

```bash
# 1. Clona el repositorio
git clone [pegar enlace del repositorio]
cd [nombre-de-la-carpeta]

# 2. (Opcional) Crea un entorno virtual
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate

# 3. Instala las dependencias
pip install -r requirements.txt

# 4. Ejecuta la aplicación
streamlit run app.py
```

Se abrirá en tu navegador. La primera vez crea las tablas y carga cuatro reportes de ejemplo para que no se vea vacía.

El portal ciudadano funciona sin configurar nada. Para entrar al **panel administrativo** necesitas configurar antes el acceso (ver «Acceso al panel y cierre de sesión»).

## Configuración

Por defecto la aplicación guarda todo en un archivo local `baches.db` (SQLite), así que puedes probarla sin configurar nada. Para usar algo distinto, define estas variables en un archivo `.env` o en los secretos de Streamlit:

| Variable | Para qué sirve |
|---|---|
| `DATABASE_URL` | Dirección de una base PostgreSQL. Si no la defines, se usa SQLite. |
| `BACHES_ADMIN_USER` | Usuario del panel administrativo. Es opcional; si no lo defines, es `admin`. |
| `BACHES_ADMIN_SALT` | Sal con la que se calcula el hash de la contraseña. Obligatoria para entrar al panel. |
| `BACHES_ADMIN_HASH` | Hash de la contraseña del panel. Obligatorio para entrar al panel (cómo calcularlo, abajo). |

> Si tu servidor no tiene datos de zonas horarias, agrega `tzdata` a `requirements.txt` para que las fechas se muestren en hora de la Ciudad de México.

## Acceso al panel y cierre de sesión

El panel administrativo se protege con usuario y contraseña. **La contraseña no está en el código ni en el repositorio:** solo se guarda su *hash* (PBKDF2-HMAC-SHA256 con 100,000 iteraciones y una salt), que tú configuras fuera de GitHub. **No existe una contraseña por defecto:** si el acceso no está configurado, nadie puede entrar al panel (el portal ciudadano sigue funcionando).

### Cómo configurarlo

1. Genera una salt:

   ```bash
   python -c "import secrets; print(secrets.token_hex(16))"
   ```

2. Calcula el hash de tu contraseña, usando la salt del paso anterior:

   ```bash
   python -c "import hashlib; print(hashlib.pbkdf2_hmac('sha256', 'MI_CONTRASENA'.encode(), 'SALt_GENERADA'.encode(), 100000).hex())"
   ```

3. Guarda los valores en los secretos de Streamlit (`.streamlit/secrets.toml` en tu computadora, o la sección de secretos de la aplicación en la nube):

   ```toml
   [auth]
   admin_user = "admin"
   password_salt = "SALt_GENERADA"
   password_hash = "EL_HASH_CALCULADO"
   max_intentos = 5
   bloqueo_segundos = 60
   ```

   También puedes usar las variables `BACHES_ADMIN_USER`, `BACHES_ADMIN_SALT` y `BACHES_ADMIN_HASH` en un archivo `.env`. Los valores `max_intentos` y `bloqueo_segundos` solo se leen de los secretos; si faltan, se usan 5 intentos y 60 segundos.

> **Importante:** no subas a GitHub tu `.env` ni `secrets.toml`, y evita dejar tu contraseña real en el historial de la terminal.

### Cómo se comporta

- **Verificación:** se compara el usuario y el hash con `hmac.compare_digest`, una comparación pensada para no filtrar información por el tiempo de respuesta.
- **Intentos fallidos:** al agotar los intentos permitidos (por defecto 5), el acceso se bloquea temporalmente (por defecto 60 segundos). Si entras correctamente, el contador se reinicia.
- **Cerrar sesión:** hay un botón en la barra lateral y otro en la parte superior del panel. Ambos usan la misma función y dejan la sesión limpia: borran el usuario activo, los intentos fallidos y el bloqueo.
- **Usuario en la bitácora:** el nombre de la sesión activa se muestra en la barra lateral y queda como operador en el seguimiento de cada reporte.

> El bloqueo funciona **por sesión del navegador**: si alguien recarga la página, el contador empieza de nuevo. Es una protección básica para un prototipo, no un control de seguridad completo.

## Tecnologías

Python, Streamlit, pandas, Altair, PostgreSQL (con psycopg2) y SQLite.

## Alcances y límites

Para que nadie se lleve una idea equivocada:

- Es un **prototipo académico**, no un sistema oficial de la Alcaldía.
- Cubre **tres colonias verificadas** de Xochimilco.
- La ruta de cuadrillas **ordena paradas por urgencia y antigüedad**, pero no calcula distancias ni trayectos con GPS, ni considera horarios o carga de trabajo.
- Las estimaciones de riesgo y los costos son **referenciales**.
- El panel tiene un solo usuario administrador, sin roles. La contraseña se guarda como hash con sal y hay un bloqueo temporal tras varios intentos fallidos, pero ese bloqueo funciona por sesión del navegador. Es suficiente para un prototipo, no para un sistema en producción.

## Escalabilidad: hasta dónde puede crecer

El proyecto está pensado como prototipo, pero se construyó con piezas separadas para que crezca sin empezar de cero. Esto es lo que ya ayuda y lo que habría que cambiar.

### Lo que ya está preparado

- **Base de datos lista para crecer.** Funciona con PostgreSQL en la nube y la misma lógica sirve con SQLite en local. Las tablas ya tienen índices en los campos que más se consultan (estado, folio).
- **Código por capas.** La interfaz, las reglas de negocio, el acceso a datos y las estimaciones viven en archivos distintos. Cambiar una regla de prioridad, por ejemplo, no obliga a tocar la pantalla.
- **Reglas transparentes.** La urgencia es una fórmula con pesos visibles, fácil de explicar, auditar y ajustar con otros criterios.
- **Entrada por CSV.** Ya permite cargar reportes de jornadas o ventanilla y actualizar rutas, así que otros canales pueden alimentar el sistema sin rehacer nada.
- **Historial de cambios.** Cada reevaluación y cada cambio de estado quedan registrados, lo que facilita auditar y medir resultados después.

### Cómo podría crecer

| Etapa | Qué se haría |
|---|---|
| **Corto plazo** | Agregar más colonias de Xochimilco. Hoy el catálogo vive en el código (`COLONIAS_XOCHIMILCO`); pasarlo a una tabla permitiría ampliarlo sin editar el programa. |
| **Mediano plazo** | Sumar otras alcaldías, guardar coordenadas y mostrar los reportes en un mapa. Con coordenadas, la ruta de cuadrillas podría calcular trayectos reales en lugar de solo ordenar por urgencia. Añadir fotografías del bache y roles de usuario (inspector, supervisor, consulta). |
| **Largo plazo** | Calibrar las estimaciones de riesgo con datos georreferenciados de incidentes, abrir una API para conectar con otros sistemas de la ciudad y publicar los datos de forma abierta. |

### Lo que habría que ajustar antes de crecer

Para ser honestos, hoy hay cosas que aguantan bien un piloto pequeño pero no un volumen grande:

- **Carga de datos.** La aplicación trae todos los reportes a memoria para armar tablas y gráficas. Con miles de reportes habría que filtrar y paginar desde la base de datos.
- **Orden de la ruta.** Se arma una lista por colonia con los reportes ya ordenados por urgencia. Para muchas paradas y varias cuadrillas haría falta un algoritmo de optimización de rutas.
- **Seguridad.** Hoy hay un solo usuario, una contraseña guardada como hash con salt (PBKDF2-SHA256) y un bloqueo temporal por sesión del navegador. Un uso real pediría usuarios individuales, roles, un hash con mayor costo de cómputo o un algoritmo como bcrypt o Argon2, y un límite de intentos controlado desde el servidor.
- **Pruebas automáticas.** Todavía no las hay. Antes de crecer conviene agregarlas, sobre todo para la prioridad, las validaciones y los CSV.
- **Estimaciones de riesgo.** Son paramétricas y orientativas. Para usarlas en decisiones reales hay que validarlas con datos de la zona.

En resumen: la base es sólida para un piloto y para crecer por etapas, pero cada salto de tamaño pide revisar estos puntos.

## Contexto académico

Proyecto académico de la Licenciatura en Ciencia de Datos para Negocios, Universidad Nacional Rosario Castellanos, Unidad Académica Magdalena Contreras.

**Autores:** 
Martínez Ventura Andrea, González Manríquez José Fernando y Sánchez Flores Brandon.
