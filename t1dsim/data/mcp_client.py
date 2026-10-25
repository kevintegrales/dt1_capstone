"""Cliente mínimo del servidor MCP de la plataforma del equipo («Gemelo P7», solo lectura).

El servidor entrega únicamente los pacientes que el equipo autorizó para uso con IA (el
filtro lo aplica la base de datos). Este cliente habla JSON-RPC sobre HTTP, llama a una
herramienta y junta todas sus páginas.

**Credenciales: nunca en el repositorio.** Se leen de variables de entorno:

* ``DM1LAB_MCP_TOKEN``, ``DM1LAB_CF_ID`` y ``DM1LAB_CF_SECRET``; o bien
* ``DM1LAB_MCP_CONFIG``: ruta a un archivo de texto con el comando ``claude mcp add …``
  que entrega el equipo (de ahí se extraen el token y los encabezados de Cloudflare).

La URL es ``https://api.dm1lab.cl/mcp`` (se puede cambiar con ``DM1LAB_MCP_URL``).
"""

import json
import os
import re
import urllib.request

DEFAULT_URL = "https://api.dm1lab.cl/mcp"
PROTOCOL_VERSION = "2025-06-18"
USER_AGENT = "t1dsim/0.1"


class MCPError(RuntimeError):
    pass


def credentials_from_env():
    """(url, token, cf_id, cf_secret) desde las variables de entorno."""
    url = os.environ.get("DM1LAB_MCP_URL", DEFAULT_URL)
    token = os.environ.get("DM1LAB_MCP_TOKEN")
    cf_id = os.environ.get("DM1LAB_CF_ID")
    cf_secret = os.environ.get("DM1LAB_CF_SECRET")
    config = os.environ.get("DM1LAB_MCP_CONFIG")
    if config and not (token and cf_id and cf_secret):
        text = open(config, encoding="utf-8").read()
        token = token or _search(r"Bearer\s+([A-Za-z0-9_\-]+)", text)
        cf_id = cf_id or _search(r"CF-Access-Client-Id:\s*([^\"\s]+)", text)
        cf_secret = cf_secret or _search(r"CF-Access-Client-Secret:\s*([^\"\s]+)", text)
        url = _search(r"(https://\S+/mcp)\b", text) or url
    if not token:
        raise MCPError("Faltan credenciales: defina DM1LAB_MCP_TOKEN (y DM1LAB_CF_ID, DM1LAB_CF_SECRET) "
                       "o DM1LAB_MCP_CONFIG con la ruta al archivo del equipo")
    return url, token, cf_id, cf_secret


def _search(pattern, text):
    m = re.search(pattern, text)
    return m.group(1) if m else None


class MCPClient:
    """Llama herramientas del servidor y junta las páginas (``siguiente_cursor``)."""

    def __init__(self, url=None, token=None, cf_id=None, cf_secret=None, timeout=120):
        if token is None:
            url, token, cf_id, cf_secret = credentials_from_env()
        self.url = url or DEFAULT_URL
        self.timeout = timeout
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            # Cloudflare rechaza (403) el User-Agent por defecto de urllib («Python-urllib/…»).
            "User-Agent": USER_AGENT,
        }
        if cf_id and cf_secret:
            self.headers["CF-Access-Client-Id"] = cf_id
            self.headers["CF-Access-Client-Secret"] = cf_secret
        self._id = 0
        self.server_info = None

    def _post(self, payload):
        req = urllib.request.Request(self.url, data=json.dumps(payload).encode(), headers=self.headers, method="POST")
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            session = resp.headers.get("Mcp-Session-Id")
            if session:
                self.headers["Mcp-Session-Id"] = session
            body = resp.read().decode("utf-8")
            content_type = resp.headers.get("Content-Type", "")
        if not body.strip():
            return None
        if "text/event-stream" in content_type:  # respuesta como eventos: tomar el último «data:»
            lines = [ln[5:].strip() for ln in body.splitlines() if ln.startswith("data:")]
            body = lines[-1] if lines else "{}"
        return json.loads(body)

    def _request(self, method, params=None):
        self._id += 1
        msg = {"jsonrpc": "2.0", "id": self._id, "method": method}
        if params is not None:
            msg["params"] = params
        out = self._post(msg)
        if out is None:
            raise MCPError(f"Respuesta vacía para {method}")
        if "error" in out:
            raise MCPError(f"{method}: {out['error']}")
        return out["result"]

    def initialize(self):
        result = self._request("initialize", {"protocolVersion": PROTOCOL_VERSION, "capabilities": {},
                                              "clientInfo": {"name": "t1dsim", "version": "0.1"}})
        self.server_info = result
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return result

    def tools(self):
        return self._request("tools/list")["tools"]

    def call(self, name, **arguments):
        """Una llamada (una página). Devuelve ``structuredContent``."""
        result = self._request("tools/call", {"name": name, "arguments": arguments})
        if result.get("isError"):
            text = " ".join(c.get("text", "") for c in result.get("content", []))
            raise MCPError(f"{name}: {text}")
        return result.get("structuredContent", result)

    def table(self, name, max_pages=10_000, **arguments):
        """Todas las páginas de una herramienta paginada, como tabla.

        Las respuestas traen ``columnas = {columna: [valores]}`` y ``siguiente_cursor``. Se
        juntan las columnas de todas las páginas en un ``pandas.DataFrame``. Devuelve
        ``(tabla, metadatos)``, donde los metadatos son los de la primera página sin las
        columnas (unidades, atribución, paciente, campos no confiables).
        """
        import pandas as pd

        page = self.call(name, **arguments)
        meta = {k: v for k, v in page.items() if k != "columnas"}
        columns = {k: list(v) for k, v in (page.get("columnas") or {}).items()}
        pages = 1
        while page.get("siguiente_cursor") and pages < max_pages:
            page = self.call(name, codigo=arguments.get("codigo"), cursor=page["siguiente_cursor"])
            for k, v in (page.get("columnas") or {}).items():
                columns.setdefault(k, []).extend(v)
            pages += 1
        meta["paginas"] = pages
        return pd.DataFrame(columns), meta
