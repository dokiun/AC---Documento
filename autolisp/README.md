# Planos HVAC en AutoCAD MEP 2024

## Archivos

- `HVAC_ALL.lsp`: carga única por `APPLOAD`. Incluye todas las rutinas.
- `HVACSCAN.lsp`: inventario geométrico del DWG, sin modificarlo.
- `HVAC_CORE.lsp`, `HVAC_DATA.lsp` y los archivos por disciplina: fuentes de `HVAC_ALL.lsp`.
- `trabajo/LABS_LA_PAZ_HVAC_TRABAJO_V12.dwg`: copia de trabajo actualizada. El DWG arquitectónico original no se modifica.

## Uso

1. Abrir `trabajo/LABS_LA_PAZ_HVAC_TRABAJO_V12.dwg` en AutoCAD MEP 2024.
2. `APPLOAD` → `HVAC_ALL.lsp`.
3. Ejecutar `HVACALL`. La rutina coteja dos referencias del DWG arquitectónico, alinea P1/P2 y aplica el acabado gráfico. Si el dibujo cambió y no coinciden, ejecutar `HVACCAL` y marcar tres puntos conocidos por planta.
4. Ejecutar `HVACAUDIT`. Cantidades esperadas: 72 difusores, 36 rejillas de retorno, 18 rejillas de extracción, 8 equipos y 6 rutas principales de agua helada.
5. Las presentaciones `HVAC_P1`, `HVAC_P2` y `HVAC_CUBIERTA` ya están creadas en A3 horizontal y llevan cajetín de la Universidad Nacional de Colombia en la esquina inferior derecha. La vista corregida de P1 es `HVAC_P1_V12` (PDF y PNG) en `vistas/`. Las vistas P2 y cubierta conservan sus salidas `V10`; el DWG V12 mantiene esas presentaciones.
6. Revisar las capas `HVAC_*`, interferencias, alturas y espacio de mantenimiento; guardar la copia con otro nombre.

Se pueden ejecutar por separado `HVACDUCT`, `HVACPIPE`, `HVACEQUIP`, `HVACACCESS`, `HVACDIFF`, `HVACANNO`, `HVACPLANS` y `HVACROOF`. Las entidades llevan datos extendidos `HVACGEN` y cada rutina evita duplicar sus propias entidades al repetirse.

`HVACSTYLE` aplica rellenos transparentes a los ductos, dibuja lamas en los terminales y conecta los terminales con ramales ortogonales coloreados. Las etiquetas completas permanecen en `HVAC_DETAIL`; se muestran con `HVACDETAILON` y se ocultan con `HVACDETAILOFF`.

## Base de datos y unidades

Los 112 tramos de ducto provienen de `datos/ductos_calculo.json`. Las dimensiones se rotulan en mm, caudales en L/s y coordenadas en metros. El DWG declara `INSUNITS=4` (mm), pero su geometría está dibujada a escala de metros; la alineación usa las coordenadas reales del archivo y evita aplicar una conversión de 1000. Si se reescala el DWG, usar `HVACCAL`.

La planta P2 toma el trazado del plano P2 como referencia. Los tramos S1-00 y R1-00 se conservan en el cálculo como subidas verticales a cubierta y se indican con penetraciones, sin dibujarlos como ductos horizontales fuera de la fachada. S2-00 y R2-00 arrancan en sus penetraciones interiores. La cubierta usa los mismos ejes de paso, con símbolos de penetración en X=27, 32,5, 34,5 y 39,8 m; Y=0,6 m. La bomba P-01 tiene símbolo de bomba centrífuga y el circuito AF/AR se conecta a sus puertos. Las plantas HVAC son de diseño y se representan con líneas y símbolos en capas separadas. `HVACSHEETS` crea las presentaciones P1, P2 y cubierta con cajetín. `HVACPLANS` queda como comando opcional para añadir marcos en modelo. `HVACROOF` sitúa esquemáticamente las dos UTA, chiller, bomba y extractores en la plataforma de cubierta +7,80 m, con bajantes de aire, tuberías AF/AR 7/12 °C, acceso y puntos de conexión. Las envolventes son reservas y deben sustituirse por dimensiones y pesos certificados del proveedor antes de montaje.

## Objetos nativos de AutoCAD MEP

El dibujo generado automáticamente es 2D editable y auditable, porque `entmake` de AutoLISP no crea correctamente objetos AECB de ducto, tubería o MvPart con conectores y catálogos. `HVACMEPDUCT` y `HVACMEPPIPE` abren los comandos nativos `DUCTADD` y `PIPEADD` para reconstruir el trazado con las preferencias de ruta, sistemas y tamaños del catálogo instalado. La rutina muestra el tamaño/caudal del tramo seleccionado; comprobar esos atributos en la paleta de Propiedades. No se marca una línea 2D como objeto MEP nativo.

## Alcance RETSIT

Los planos identifican redes, equipos, caudales y tamaños para las memorias de diseño. La cubierta reserva acceso y señala soportes, antivibratorios, aislamiento exterior y drenajes. Estas medidas requieren detalle constructivo y verificación estructural. El [RETSIT, Resolución 40773 de 2023, numeral 4.2.5.1](https://www.minenergia.gov.co/documents/11504/Anexo_General_RETSIT_resoluci%C3%B3n_40773_de_29_dic_2023.pdf#page=60) exige que la documentación de diseño incluya análisis de riesgo, cálculos, especificaciones y planos de planta, equipos, ductos y tuberías. La revisión de coordinación, soportes, accesibilidad, aislamiento, materiales y firma profesional corresponde al expediente final. Estos archivos no emiten declaración de conformidad.







## Corrección P1

Los contornos P1-C1 y P1-C2 del DWG ocupan la franja local Y=5 a 12 m. Los difusores de UTA-02 están ahora en Y=6,5 y 10,5 m y las rejillas de retorno en Y=10,8 m, dentro de ambos recintos. Los conductos de llegada desde B1/B2 se mantienen.

