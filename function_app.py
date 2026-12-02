import json
import os

import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


@app.route(route="health", methods=["GET"])
def health(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps({"status": "development", "mode": os.getenv("MIGRATEIQ_MODE", "local"),
                    "cloud_verified": False}),
        mimetype="application/json",
    )
