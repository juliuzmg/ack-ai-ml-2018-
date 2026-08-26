#!/usr/bin/env bash
set -euo pipefail

RG="${AZURE_RESOURCE_GROUP:-rg-mock-cliente-api}"
LOC="${AZURE_LOCATION:-eastus}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if ! command -v az >/dev/null 2>&1; then
  echo "Azure CLI (az) no está instalado. Instálalo y ejecuta az login."
  exit 1
fi

echo "Creando grupo de recursos $RG en $LOC..."
az group create --name "$RG" --location "$LOC" --output none

echo "Desplegando infraestructura Bicep..."
az deployment group create \
  --resource-group "$RG" \
  --template-file "$ROOT/infra/main.bicep" \
  --name mock-cliente-api \
  --output none

FUNC="$(az deployment group show \
  --resource-group "$RG" \
  --name mock-cliente-api \
  --query properties.outputs.functionAppName.value -o tsv)"

ENDPOINT="$(az deployment group show \
  --resource-group "$RG" \
  --name mock-cliente-api \
  --query properties.outputs.clienteEndpoint.value -o tsv)"

echo "Empaquetando función $FUNC..."
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
(
  cd "$ROOT/mock-cliente-api"
  zip -qr "$TMP/mock-cliente-api.zip" . \
    -x '.venv/*' -x '__pycache__/*' -x '.pytest_cache/*' -x 'tests/*' -x '*.pyc'
)

echo "Publicando código (build remoto Python)..."
az functionapp deployment source config-zip \
  --resource-group "$RG" \
  --name "$FUNC" \
  --src "$TMP/mock-cliente-api.zip" \
  --build-remote true \
  --timeout 600 \
  --output none

echo
echo "API publicada:"
echo "  POST $ENDPOINT"
echo "  GET  $ENDPOINT?contrato=CT-1&rfccliente=XAXX010101000"
echo "  GET  https://${FUNC}.azurewebsites.net/api/health"
echo
echo "Ejemplo:"
echo "  curl -s -X POST '$ENDPOINT' -H 'Content-Type: application/json' -d '{\"rfccliente\":\"IVM850315K69\"}'"
