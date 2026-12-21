---
name: model-strategy
version: 3.2.0
type: skill
author: Lukas Geiger
created: 2026-03-15
updated: 2026-12-20
description: "Usar cuando se seleccione y configure el modelo LLM y esfuerzo de razonamiento idóneo en flujos multiagente y subagentes (ej. 'elegir modelo para la tarea', 'estrategia de modelos para subagentes', 'seleccionar modelo revisor', /model-strategy). Asigna niveles de modelo según roles específicos (pensador, trabajador, revisor, escalación) equilibrando coste y calidad. NO usar para contabilidad de presupuesto de tokens en ejecución (usar infrastructure/budgetierung)."
standalone: true
anthropic_compatible: true
bach_compatible: false
bach_origin: true
category: dev
tags: [model-switching, orchestration, multi-model, cost-optimization, routing, cross-agent, advisor, roles]
language: es
status: active
visibility: public
dependencies: {'tools': [], 'services': [], 'protocols': [], 'python': []}
provenance: {'origin': 'bach', 'origin_path': 'system/skills/workflows/ing-strategie.md', 'origin_version': '2.0.0', 'origin_repo': 'github.com/ellmos-ai/bach', 'last_sync_from_origin': '2026-03-15', 'last_sync_to_origin': None, 'local_changes_since_sync': True}
---


<img src="../banner.png" width="100%" alt="model-strategy banner">

> **Español** — Versión oficial en español de `model-strategy`.

# Estrategia de cambio de modelo (Español)

> Estrategia multimodelo basada en roles: configuración en lugar de un catálogo codificado en el
> texto, roles en lugar de una tabla rígida de puntuaciones, revisión obligatoria para borradores
> y cambio de proveedor para revisiones independientes.

---

## 0. Configuración

**Los modelos no pertenecen a este texto.** Qué modelos concretos, proveedores y rutas de
invocación existen en cada momento cambia más rápido de lo que un skill puede mantenerse de forma
razonable — y además difiere según el usuario. Por ello, este skill describe únicamente **roles y
principios**; el catálogo real vive en un archivo de configuración dentro de la carpeta del skill.

### Orden de carga

1. **Archivo local** en la carpeta del skill: `models.local.json` o `models.private.json` (ambos
   patrones de nombre ya están cubiertos por el `.gitignore` de esta biblioteca,
   `skills/**/*.local.*` y `skills/**/*.private.*` — nunca publicar, nunca hacer commit). Si está
   presente, este es el catálogo autoritativo.
2. **Valores predeterminados neutrales de reglas** `models.defaults.json` (versionado, neutral
   respecto a modelos) — define la taxonomía de roles, las dimensiones de puntuación de
   dificultad, la escala de esfuerzo de razonamiento, las salvaguardas para borradores y las
   reglas para trabajadores pequeños sin alterar las configuraciones locales.
3. **Archivo de ejemplo** `models.example.json` en la misma carpeta — una plantilla neutral con
   marcadores de posición que muestra el esquema del catálogo. Sirve únicamente como plantilla para
   crear tu propio archivo local, nunca como catálogo para ejecuciones reales.
4. **Descubrimiento en vivo**, cuando faltan o están incompletos los archivos locales o
   predeterminados: ¿qué modelos ofrece realmente el entorno de ejecución actual (p. ej., el enum
   `model` de una herramienta nativa de subagentes, `codex debug models --bundled` o la lista de
   modelos propia de una aplicación)? Un modelo adivinado es peor que uno medido brevemente.

**En caso de conflicto, gana la medición en vivo.** Un archivo de configuración puede quedar
obsoleto (un modelo fue retirado, renombrado o reemplazado); una medición reciente contra el propio
entorno de ejecución prevalece sobre cualquier fuente textual, incluida tu propia configuración
local. Menciona brevemente el conflicto y actualiza después el archivo de configuración en lugar de
sobrescribirlo en silencio.

**`deprecated: true` significa: no usar nunca.** Una entrada del catálogo marcada como `deprecated`
se conserva por motivos de reconocimiento e historial (para que un agente pueda interpretar una
mención antigua), pero nunca se elige para una tarea nueva — ni siquiera como respaldo.

### Esquema (véase `models.example.json`)

Cada entrada del catálogo incluye: `id`, `provider`, `invoke` (patrón de invocación, sin rutas
reales en el ejemplo), `effort_levels`, `roles` (véase la Sección 1), `strengths`, `weaknesses`,
`guardrails` (restricciones de fiabilidad tales como «solo borrador», «no debe escribir por sí
mismo en el sistema de archivos», «revisión estricta» — véase la Sección 3), `budget_hint`
(puntero al skill `budgetierung`), `verified` (se ha confirmado la disponibilidad en tu propio
entorno de ejecución, véase la Sección 5) y `deprecated`.

---

## 1. Roles en lugar de una jerarquía rígida de modelos

La elección de un modelo responde primero a **qué rol** necesita una tarea, y solo después a qué
modelo concreto cubre actualmente ese rol de la mejor manera o al menor coste. Los roles son más
estables que los nombres de los modelos: un modelo se sustituye, el rol permanece.

| Rol | Cuestión | Rasgo típico |
|---|---|---|
| **Pensador/decisor** | arquitectura, estrategia, requisitos ambiguos, sopesar alternativas | costoso, se usa de forma selectiva en lugar de continua |
| **Trabajador continuo** | implementación sostenida a lo largo de muchos pasos: desarrollo, depuración, tareas estándar | lo bastante económico para ejecutarse de forma continua |
| **Generador de borradores** | primera pasada rápida (diseño, texto, código, estructura, traducción) | rápido, pero sujeto a revisión obligatoria (Sección 3) |
| **Revisor/aceptación** | verifica los resultados de otros modelos | más sólido cuando el proveedor difiere del autor (Sección 4) |
| **Escalación** | se incorpora únicamente para el paso individual más difícil | nunca para toda la ejecución, siempre justificado brevemente |

Un mismo modelo puede asumir varios roles (p. ej., actuar tanto de trabajador continuo como de
revisor ocasional). Qué modelos cubren actualmente cada rol reside en la configuración (Sección 0),
no aquí. Para la clase más pequeña de trabajadores (coste por tarea, calidad según el tipo de
tarea), véase la Sección 7.

### Orientación aproximada de dificultad (no una tabla fija)

Una puntuación calculada sobre dimensiones fijas (claridad, complejidad, creatividad, contexto,
criticidad) puede servir como **orientación aproximada** para distinguir entre un trabajador
continuo y un pensador/escalación — no es un mecanismo vinculante que determine automáticamente un
modelo:

```
SCORE = (10 - CLARITY) + COMPLEXITY + CREATIVITY + CONTEXT + CRITICALITY   (cada dimensión 0-10)
```

Puntuación baja → basta un trabajador continuo, o incluso un modelo local económico o sin coste de
tokens. Puntuación alta (requisitos persistentemente contradictorios, demostración matemática,
estadística con consecuencias de gran alcance) → pensador/escalación, normalmente seguido de
revisión. El amplio caso habitual del trabajador continuo se sitúa entre ambos extremos. El umbral
exacto para escalar depende del catálogo actual (algunos usuarios solo tienen dos asignaciones de
roles, otros seis) y, por tanto, no pertenece a una tabla fija en este texto.

---

## 2. El esfuerzo de razonamiento como eje independiente

El esfuerzo de razonamiento (p. ej., `low`/`medium`/`high`/`xhigh`/`max`, o un escalonamiento más
fino o distinto según el proveedor) es un eje **independiente de la elección de modelo o rol**:
primero elige un modelo adecuado y disponible en vivo para el rol, y después ajusta su profundidad
de pensamiento a la dificultad de la tarea.

- Niveles bajos para subtareas rutinarias y bien definidas.
- Niveles altos para ciencia, construcción de demostraciones y decisiones de arquitectura con
  consecuencias reales.
- Una vía en amplitud (subtareas paralelas y claramente separadas en lugar de mayor profundidad en
  un solo hilo) solo cuando el entorno de ejecución actual ofrezca un modo dedicado para ello y se
  cumpla la regla vigente de confirmación y costes para despliegues amplios o difíciles de estimar.

**Ningún nivel de esfuerzo amplía los derechos de escritura, coste, aprobación o publicación.** Las
delegaciones permanecen dentro de la autoridad existente (véase la Sección 5). Si un nivel no está
disponible en el entorno de ejecución actual, se indica explícitamente y se utiliza en su lugar un
nivel realmente disponible — nunca se reporta en silencio como éxito de la estrategia planificada
con un comportamiento más económico.

Los pasos individuales de larga duración o intensivos en cómputo pertenecen — con independencia del
nivel de esfuerzo — al host de cómputo designado, no a la máquina interactiva local; el umbral para
ello es una regla del entorno, no una regla de estrategia de modelos.

---

## 3. Revisión obligatoria para modelos de borrador

Los modelos en el rol de **generador de borradores** entregan por diseño un borrador, nunca una
entrega finalizada — sin importar cuán buena sea la primera impresión. Esto no es un juicio global
sobre un modelo específico, sino una propiedad del rol: las primeras pasadas rápidas son valiosas
porque son rápidas y, exactamente por esa razón, más propensas a errores.

De ello se derivan tres reglas fijas, independientes del modelo concreto:

1. **Todo borrador se verifica antes de adoptarse** — mediante un modelo trabajador o revisor,
   nunca por simple confianza en la calidad aparente del borrador.
2. **Un modelo de borrador preferiblemente no escribe por sí mismo en el sistema de destino**
   (sistema de archivos de destino, base de datos de producción, ubicación publicada). Devuelve el
   resultado y un modelo verificado lo aplica. Esta salvaguarda se especifica de forma concreta en
   la entrada correspondiente del catálogo (`guardrails`), ya que se implementa de manera distinta
   según la herramienta.
3. **Los dominios estrechamente acotados** (p. ej., LaTeX, texto jurídico o numérico, código
   relevante para la seguridad) reciben una revisión **más estricta** que el texto general, incluso
   cuando la experiencia indique que el modelo de borrador suele rendir bien en ellos.

---

## 4. Cambio de proveedor para revisiones independientes

Una revisión tiene el máximo peso cuando el autor y el revisor **no comparten proveedor ni
comparten modelo** — de lo contrario, pueden compartir los mismos puntos ciegos.

- **Patrones de revisión:**

  | Patrón | Cómo funciona | Cuándo usar |
  |---|---|---|
  | **Asesor de sesión** | el usuario define un revisor en la sesión activa y el agente lo invoca deliberadamente | estándar para demostraciones/arquitectura |
  | **Orquestador como revisor** | el modelo coordinador o más capaz revisa la salida de un subagente trabajador | el orquestador ya es más capaz que el trabajador |
  | **Contra-agente / cambio de proveedor** | el modelo A (proveedor 1) trabaja, el modelo B (proveedor 2) revisa de forma adversaria | verificación independiente, dos perspectivas, máximo peso probatorio |
  | **Recomendación en lugar de autoejecución** | el agente recomienda explícitamente: «aborda esto con el rol de escalación más revisión» | la sesión actual es demasiado débil para el paso |

- **Cuándo usar revisión:** construcción de demostraciones matemáticas, decisiones de arquitectura
  con consecuencias a largo plazo, metodología estadística o diseño de estudios, errores complejos
  tras varios ciclos de depuración infructuosos y todo borrador de la Sección 3.
- **Cuándo no hace falta revisión:** código rutinario, contenido, formato; tareas bien definidas y
  no críticas dentro de un enfoque ya validado.
- **Las debilidades documentadas pertenecen a la configuración, no aquí** — p. ej., «el modelo X no
  es apto para revisiones matemáticas» corresponde a una entrada `weaknesses` en el catálogo,
  porque cambia con el modelo, no con el skill.

---

## 5. Los permisos dependen de la tarea, no del modelo

Deliberadamente **no existe una matriz de permisos indexada por nombre de modelo** (qué modelo
puede eliminar archivos, cuál puede ejecutar comandos del sistema). Una matriz así sugiere que los
permisos son una propiedad del modelo, cuando en realidad son una propiedad de la **tarea y de la
autoridad concedida**:

- Lo que un agente puede leer, escribir, eliminar o ejecutar se deriva del sandbox del entorno de
  ejecución actual, del alcance de la tarea y de la aprobación del usuario — no de si responde un
  modelo costoso o uno económico.
- Las salvaguardas del catálogo (campo `guardrails`) son **notas de fiabilidad**, no una concesión
  ni restricción de derechos: «solo borrador» indica cuánto confiar en el resultado, no qué está
  técnicamente permitido.
- Una delegación (a un subagente, a un agente externo o a otro modelo) permanece dentro de la
  autoridad de la ejecución que delega. No amplía nada.

### Escalación y desescalación (patrones, no nombres de modelos)

- **Hacia arriba (el rol pasa a pensador/escalación):** se requiere una decisión de arquitectura,
  deben integrarse varios sistemas, los requisitos son contradictorios o poco claros, hace falta
  planificación estratégica o persiste un error crítico tras varios ciclos infructuosos.
- **Lateral (otro rol, mismo nivel):** investigación fuera del dominio, revisión independiente o
  una herramienta especialista de otro proveedor.
- **Hacia abajo (desescalación):** el concepto ya está definido → el trabajador continuo asume la
  implementación; la tarea es trivial o repetitiva → un modelo más económico toma el relevo; una
  tarea puramente textual sin acceso a herramientas → un modelo local sin coste de tokens toma el
  relevo, siempre que esté realmente en inventario y verificado (`verified: true` en el catálogo).

### Regla de transparencia ante cambios de modelo

**Todo cambio silencioso de modelo respecto al catálogo configurado debe notificarse.** Si un
entorno de ejecución, por iniciativa propia (cuota, disponibilidad o valor predeterminado interno),
elige un modelo distinto al establecido en `models.local.json`/`models.private.json`, no se trata
de un error, pero debe indicarse con transparencia — nunca reportarse en silencio como éxito de la
estrategia planificada. Esto se aplica con independencia de qué dos modelos concretos intervengan;
versiones anteriores de este skill citaban un par específico de modelos como caso precedente — la
regla se mantiene desde entonces deliberadamente neutral para no depender de una única sustitución.

---

## 6. Presupuestos, flujo y asignación de roles — punteros en lugar de mantenimiento duplicado

Este skill responde a **qué rol** y **con qué rigor (esfuerzo, revisión)**. Dos cuestiones vecinas
no se responden aquí de forma deliberada, para evitar mantenimiento duplicado:

- **«¿Con qué frecuencia puedo usar un modelo costoso o escaso?»** → skill `budgetierung`:
  negociación de cuotas por ventana temporal, cuenta corriente y comprobación previa de piezas
  antes de escalar. `budget_hint` en el catálogo apunta exactamente aquí.
- **«¿Cómo desgloso la tarea, delego paquetes de trabajo y acepto resultados?»** → skill
  `orchestrator` (protocolo para descomponer, asignar y aceptar) o skill `choose-your-orchestrator`
  (cuando aún debe acordarse la propia forma de orquestación — un contrato de sesión para ranuras
  de modelos, paralelismo, profundidad de generación de subagentes, límites de escritura,
  aceptación y escalación).

---

## 7. Trabajadores pequeños (clase Haiku): calidad y coste por tarea

Medido en 2026-10 (Haiku 5.5, `claude-haiku-5-5`; familia en ese momento: Fable 5.1, Opus 5.5,
Sonnet 5.5, Haiku 5.5; unas 30 ejecuciones, comparadas frente a Sonnet 5.5). Precios por millón de
tokens (a fecha 2026-10-06): Haiku 5.5 $0.10/$0.50 (hasta 100k de prompt), Sonnet 5.5 $2/$10,
Opus 5.5 $4/$20 — por token, alrededor de 1/20 de Sonnet y 1/40 de Opus. Los precios y hallazgos
envejecen con los modelos: en caso de conflicto, gana una medición reciente (Sección 0).

**Trampa de eficiencia: barato por token ≠ barato por tarea.** Un subagente Haiku dentro del
harness de Claude Code consume ~180–360k tokens por tarea, incluso para un archivo de 193 líneas.
La carga base (~45–65k tokens por turno) proviene del harness (listados de skills, agentes y MCP,
hooks de arranque), no del `CLAUDE.md` del proyecto (medición repetida tras acortar el archivo de
reglas: 186k → 182k). Contramedidas:

- **Agrupar (bundling):** varias subtareas por trabajador para pagar la carga base una sola vez;
  nunca un subagente por documento.
- **Trabajador headless simple** para trabajos masivos con entrada fija: `claude -p --model haiku
  --strict-mcp-config --mcp-config '{"mcpServers":{}}' --disable-slash-commands --tools Read,Write`
  → medido en $0.018 por traducción de README (mismo perfil de tokens: Sonnet ≈ $0.35,
  Opus ≈ $0.66). `--bare` (sin `CLAUDE.md` ni hooks) ahorra aún más, pero requiere clave de API.
  Para volúmenes muy grandes, utiliza la API/batch en lugar de subagentes.
- **Resultado como archivo más un informe de 3–5 líneas**, con pocas llamadas a herramientas.

**Calidad según tipo de tarea (medida):**

| Tipo de tarea | Hallazgo |
|---|---|
| Comprobación de fidelidad antiguo → nuevo (enjambre de revisión) | muy buena; detectó 2 errores críticos que pasaron por alto tanto el autor como el script de verificación; ~6 % de falsas alarmas |
| Revisión de código de un solo archivo | buena; 8 hallazgos reales frente a 6 del modelo de comparación, 4 hallazgos adicionales en un segundo archivo; cada hallazgo requiere contracomprobación |
| Traducción (p. ej., READMEs DE→EN) | buena (~9/10); paridad completa; la terminología deriva entre ejecuciones → usar glosario; etiquetas de UI y marcadores requieren contexto |
| Comparación documentación↔código | buena; sin falsas alarmas en comprobaciones puntuales |
| Mapeo de duplicados | utilizable; ~85–90 % de exhaustividad (recall) frente al modelo de comparación, ~1 falsa alarma por sección |
| Corrección pequeña y claramente especificada con test | buena |
| Mecánica (tests en worktree, rebase, PR, resumen de estado) | buena; informa con honestidad sobre inestabilidad (flakiness) y bloqueos, no elude salvaguardas |

**Recomendaciones:**

1. Traducción masiva (documentación, READMEs, cadenas i18n): muy adecuada, con un archivo de glosario, regla de paridad 1:1 y muestreo puntual por un modelo más capaz; agrupa muchos documentos por trabajador o utiliza el trabajador headless simple o la API por lotes (batch) — nunca un subagente por documento.
2. Enjambres de revisión (fidelidad antiguo→nuevo, documentación↔código, antes/después, existencia de enlaces y rutas): el mejor caso de uso — un segundo lector independiente que detecta lo que el autor pasó por alto.
3. Actualización de una base documental siguiendo el patrón *modelo pequeño mapea → trabajador continuo redacta → modelo pequeño verifica → pensador aprueba*; nunca dejes que el modelo pequeño reescriba textos normativos por su cuenta.
4. Precomprobación de revisión de código por archivo y correcciones pequeñas, claramente especificadas y acompañadas de un test.
5. Mecánica: ejecuciones de tests, lecturas de verificación (readbacks), evaluación de logs y resúmenes de estado mediante `git grep`.
6. **No usar** para decisiones de arquitectura, fusión (merge) o seguridad, archivos de reglas normativas ni grandes síntesis entre múltiples archivos.
7. Reglas de eficiencia: agrupar tareas por trabajador, entregar el resultado como archivo más un informe de 3–5 líneas, usar pocas llamadas a herramientas y nunca aceptar resultados sin verificar (la Sección 3 también se aplica aquí).

**Regla de uso:** Este modelo es una herramienta de borrador y revisión (rol *generador de
borradores* o segundo lector en un enjambre de revisión, Sección 1) — no una autoridad de
aprobación ni un trabajador continuo predeterminado. El trabajo productivo se ejecuta en el
trabajador continuo configurado; la clase pequeña se emplea únicamente a petición explícita del
usuario. Los trabajos masivos con entrada fija se tramitan preferiblemente mediante la API (batch,
≈ $0.001 por README), no mediante un subagente dentro del harness.

---

## Changelog

### 3.2.0 (2026-11-27)
- Externalizados los valores predeterminados neutrales de taxonomía, puntuación, esfuerzo y salvaguardas en `models.defaults.json` (dejando intactos `models.local.json` y `models.example.json`).

### 3.1.0 (2026-10-11) — Medición de trabajadores pequeños (clase Haiku)
- Nueva Sección 7: Haiku 5.5 como trabajador, medido en 2026-10 (calidad por tipo de tarea, precios, recomendaciones)
- Documentada la trampa de eficiencia: subagente ~180–360k tokens por tarea (carga base del harness ~45–65k por
  turno); contramedidas: agrupación, trabajador headless simple ($0.018 por traducción de README) y API/batch
  para trabajos masivos
- Regla de uso: clase pequeña solo por petición explícita, trabajo productivo en el trabajador continuo
- La lista del esquema en la Sección 0 incluye ahora `verified` (el campo ya se utilizaba en `models.example.json`
  y en la Sección 5)

### 3.0.0 (2026-10-03) — Cambio incompatible: catálogo de modelos externalizado
- Eliminado el catálogo de modelos del texto del skill y trasladado a `models.example.json`
  (versionado, neutral) más un archivo de configuración local no publicado (`models.local.json` /
  `models.private.json`, ya cubierto por `.gitignore` como privado)
- Documentado el orden de carga: archivo local → archivo de ejemplo → descubrimiento en vivo; en
  caso de conflicto gana la medición en vivo; `deprecated: true` no se utiliza nunca
- Sustituida la jerarquía rígida de modelos de niveles 1 a 4 y la tabla fija puntuación→modelo por
  cinco roles (pensador/decisor, trabajador continuo, generador de borradores, revisor/aceptación,
  escalación); la puntuación queda solo como orientación aproximada
- Añadida la revisión obligatoria para modelos de borrador como sección propia (obligación de
  revisión, sin escritura directa en el sistema de destino, revisión más estricta en dominios
  acotados)
- Cambio de proveedor para revisiones independientes como principio en lugar de recomendar un par
  fijo de modelos
- Eliminada la matriz de permisos por nombre de modelo — los permisos dependen de la tarea y la
  autoridad, no del modelo; las salvaguardas son notas de fiabilidad, no cláusulas de permisos
- Eliminados la ruta concreta de invocación de companion-1.0.4, la cadena fija de escalación
  Ollama/Haiku y la antigua regla de precedencia entre modelos concretos, integrando esta última en
  una regla neutral de «todo cambio silencioso de modelo debe notificarse»
- Redirigidos los presupuestos al skill `budgetierung` y el flujo de delegación/asignación de roles
  a `orchestrator`/`choose-your-orchestrator` en lugar de duplicarlos

### 2.2.0 (2026-09-02)
- Añadido el esfuerzo de razonamiento como eje ortogonal a la elección de modelo (`xhigh`, `max`
  deliberado, `ultracode` orientado a amplitud)
- Aclarado el umbral de cómputo local junto con los límites de entorno de ejecución, coste y
  autoridad

### 2.1.0 (2026-07-02)
- REGLA DE PRECEDENCIA: un modelo específico sustituyó a otro en todas las recomendaciones de nivel
  4, revisión y demostraciones (decisión del usuario; neutralizada en 3.0.0)
- Añadida advertencia sobre cambios silenciosos de modelo

### 2.0.0 (2026-06-12)
- Delegación entre agentes: agentes externos y un modelo local como destinos de enrutamiento
- Emparejamiento de asesores: 4 patrones (asesor de sesión, orquestador como revisor,
  contra-agente, recomendación al usuario)
- Matriz de alcanzabilidad: documentado iniciable como subagente frente a exclusivo del usuario
- Escalación lateral hacia agentes externos (investigación, revisión)
- Umbrales de puntuación ampliados

### 1.0.0 (2026-03-15)
- Adaptado desde BACH v3.8.0 (ing-strategie v2.0.0)

---

*Adaptado desde BACH v3.8.0 | Basado en roles desde 3.0.0*
