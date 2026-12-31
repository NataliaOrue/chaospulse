# ChaosPulse

Proxy de chaos testing para APIs. Se pone entre tu app y la API real, e inyecta latencia y errores para probar que tu app se banca los fallos.

Tu app -> ChaosPulse (:8001) -> API real (ej: httpbin.org)

## Instalacion

uv pip install -e .

## Configuracion

Edita chaos.yaml:

```yaml
target_url: "https://httpbin.org"
port: 8001
fault:
  latency_ms: 500
  error_rate: 0.2
  error_status: 500
```

## Uso

Levanta el server:

```
PYTHONPATH=src python -m chaospulse.cli
```

Proba que anda:

```
curl http://localhost:8001/get
```

## Control en caliente

Ver el caos actual:

```
curl http://localhost:8001/__chaos
```

Romper todo a proposito (100% de errores):

```
curl -X POST http://localhost:8001/__chaos -H "Content-Type: application/json" -d '{"error_rate": 1.0}'
```

Volver a la normalidad:

```
curl -X POST http://localhost:8001/__chaos -H "Content-Type: application/json" -d '{"error_rate": 0.0, "latency_ms": 0}'
```

## Que inyecta

- Latencia: duerme cada request latency_ms antes de reenviarla
- Errores aleatorios: con probabilidad error_rate devuelve error_status sin llamar a la API real
- Forward: si no inyecta caos, reenvia metodo, headers, query y body tal cual

## Stack

Python + FastAPI + httpx + Pydantic + Typer + Uvicorn