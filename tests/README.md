# Pruebas automáticas

Comprueban que el código siga funcionando y que el simulador reproduzca el artículo original. No usan datos reales ni
credenciales.

```bash
pytest
```

| Archivos | Qué revisan |
|---|---|
| `test_phase*.py`, `test_baselines.py`, `test_imputation.py` | Gemelo digital |
| `test_platform_adapter.py`, `test_hupa_reader.py`, `test_replay_real.py` | Lectura y uso de datos reales, con ejemplos inventados |
| `test_mpc_*.py`, `test_anticipated_meals.py`, `test_meal_pattern.py`, `test_forecast_modes.py` | MPC |
| `test_mgipsim.py`, `test_bench.py` | Simuladores externos y corredor de experimentos |
| `test_poblacion.py`, `test_pruebas_finales.py`, `test_s0.py` | Prueba final |
| `test_rl.py` | Aprendizaje reforzado (requiere `pip install -e ".[rl]"`) |
