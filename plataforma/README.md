# Plataforma de captura de datos (espacio reservado)

**La plataforma todavía no está en este repositorio.** Es la aplicación web que reúne los datos del sensor, la insulina,
las comidas y el ejercicio (sección 3.2, Figura 1 y Tabla 1 del informe). Se desarrolló en un repositorio aparte y está
previsto unirla aquí, en esta carpeta.

Lo que sí está aquí es el puente entre la plataforma y el modelo:

| Pieza | Qué hace |
|---|---|
| [`t1dsim/data/`](../t1dsim/data/README.md) | Lee los datos de la plataforma y los lleva al formato del gemelo |
| [`scripts/datos/`](../scripts/datos/README.md) | Explora esos datos |
| `tests/test_platform_adapter.py` | Prueba la lectura con datos inventados |

Para quien haga la unión: [`MENSAJE_PARA_IA.md`](MENSAJE_PARA_IA.md).
