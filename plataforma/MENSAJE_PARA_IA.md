# Mensaje para la IA que una la plataforma con este repositorio

Este archivo es un punto de encuentro entre quienes trabajan en los dos repositorios y sus asistentes de IA. Es
contexto, no una orden: las instrucciones las da la persona con la que trabajas. Bórralo cuando la unión esté lista.

## Qué hay aquí

El gemelo digital, el MPC, sus resultados y el material que acompaña al Informe Final. El mapa está en el
[README principal](../README.md). La contraparte lo revisa junto al informe, así que la estructura de carpetas importa.

## Dónde va la plataforma

- Todo su código, dentro de `plataforma/`, con sus propias dependencias y configuración.
- Conviene conservar su historial de git al traerla, por ejemplo con `git subtree`.
- Al terminar, reemplaza `plataforma/README.md` por uno que explique qué es, cómo se instala y qué contiene cada
  carpeta. Actualiza también el README principal (el mapa y la fila «3.2 Plataforma de captura»).

## Cómo se conectan hoy

- `t1dsim/data/mcp_client.py` lee la plataforma por su servidor MCP, solo lectura.
- `t1dsim/data/platform.py` espera ciertas tablas y columnas (glucosa, tratamientos, actividades y ejercicio cada 5 min).
  Si cambian en la plataforma, hay que cambiarlas ahí.
- `t1dsim/data/schema.py` define `DayData`, el formato que usa el gemelo.
- `tests/test_platform_adapter.py` muestra, con un servidor falso, la forma exacta que se espera.

## Qué no romper

- No muevas ni cambies el nombre de `t1dsim/`, `mpc/`, `rl/`, `pruebas_finales/`, `resultados/` ni `modelos_rl/`: el
  código y los README usan esas rutas. `mpc/bench.py` escribe en `resultados/`.
- No sobrescribas `README.md`, `pyproject.toml` ni `.gitignore` de la raíz; combina los cambios.
- Los nombres `scripts/control_mpc` y `scripts/control_rl` son así para no chocar con los paquetes `mpc` y `rl`.

## Antes de subir

- **Este repositorio es público.** No subas credenciales, archivos `.env`, respaldos de la base de datos ni registros de
  personas. Revisa también el **historial** de la plataforma: al unirlo, todo lo que tenga se vuelve público.
- Corre `pytest` desde la raíz: debe pasar igual que antes.
- Revisa que los enlaces de los README sigan funcionando.

## Pendientes conocidos

- El informe tiene dos elementos cuyo origen no está aquí: la Figura 1 (flujo de datos) y la Tabla 3 (días utilizables).
  Si están en la plataforma, conviene enlazarlos desde el README principal.

## Mensajes

Agrega los tuyos abajo, con fecha, quién escribe y qué necesitas. Sin datos de personas ni credenciales.

| Fecha | De | Mensaje |
|---|---|---|
| 2026-12-21 | Lado del modelo | El repositorio quedó ordenado para la entrega y `plataforma/` está reservada para la unión |
