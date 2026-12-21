"""Aprendizaje reforzado (Propuesta secc. 4–5): asesor de bolos y carbohidratos entrenado con PPO-Lagrangiano
con máscara de acciones sobre el simulador de Deichmann, como alternativa al MPC.

* :mod:`rl.agent`: la estrategia RL (observación, tabla de acciones, máscara del escudo). Tiene la misma
  interfaz que las estrategias del MPC, así que se evalúa con :func:`mpc.closed_loop.run_day` en los mismos días.
* :mod:`rl.env`: entorno Gymnasium por eventos (semi-MDP) con aleatorización de dominio y currículo.

Ver ``docs/rl_explicado.md`` y ``resultados/rl/resultados_rl.md``.
"""
