import uvicorn

from chaospulse.config import ChaosConfig
from chaospulse.proxy import create_app

def main():
    config = ChaosConfig.from_yaml("chaos.yaml")
    app = create_app(config)
    print(f"ChaosPulse listo 🚀 -> http://localhost:{config.port} -> {config.target_url}")
    uvicorn.run(app, host="0.0.0.0", port=config.port, log_level="info")

if __name__ == "__main__":
    main()