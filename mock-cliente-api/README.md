# Mock Cliente API

API mock lista para Azure Functions (Consumption / Linux / Python 3.11).

No consulta sistemas reales. Acepta `contrato` y/o `rfccliente` (ambos opcionales) y siempre responde con un **cliente ficticio** y el correo fijo del vendedor **julio.morales@gcg.com.mx**.

## Contrato

### Entrada (POST `/api/cliente`)

```json
{
  "contrato": "CT-2026-000184",
  "rfccliente": "IVM850315K69"
}
```

Los dos campos son opcionales. También se aceptan los alias `rfcCliente`, `rfc_cliente` y `rfc`.

Equivalente GET:

```
GET /api/cliente?contrato=CT-2026-000184&rfccliente=IVM850315K69
```

### Salida

```json
{
  "esMock": true,
  "criterioBusqueda": {
    "contrato": "CT-2026-000184",
    "rfccliente": "IVM850315K69"
  },
  "cliente": {
    "id": "CLI-1001",
    "nombre": "María Fernanda Castillo Reyes",
    "razonSocial": "Industrias del Valle de México S.A. de C.V.",
    "rfc": "IVM850315K69",
    "contrato": "CT-2026-000184"
  },
  "vendedor": {
    "nombre": "Julio Morales",
    "correo": "julio.morales@gcg.com.mx",
    "puesto": "Ejecutivo de cuenta"
  }
}
```

Si envías `contrato` o `rfccliente`, se reflejan en el cliente devuelto para simular la búsqueda.

Especificación OpenAPI: [`openapi.yaml`](openapi.yaml).

## Probar en local

```bash
cd mock-cliente-api
python3 run_local.py
```

```bash
curl -s http://localhost:8080/api/health
curl -s -X POST http://localhost:8080/api/cliente \
  -H "Content-Type: application/json" \
  -d '{"rfccliente":"IVM850315K69"}'
```

Pruebas:

```bash
cd mock-cliente-api
pip install -r requirements-dev.txt
pytest
```

## Publicar en Azure

### 1. Un solo comando (Azure CLI)

```bash
az login
chmod +x infra/deploy.sh
./infra/deploy.sh
```

Variables opcionales: `AZURE_RESOURCE_GROUP` (default `rg-mock-cliente-api`) y `AZURE_LOCATION` (default `eastus`).

### 2. GitHub Actions

1. Crea un service principal con acceso al subscription o al resource group:

```bash
az ad sp create-for-rbac --name gh-mock-cliente-api \
  --role contributor \
  --scopes /subscriptions/<SUBSCRIPTION_ID> \
  --sdk-auth
```

2. En el repositorio, agrega el secreto `AZURE_CREDENTIALS` con el JSON resultante.
3. Opcional (OIDC): secretos `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` y `AZURE_SUBSCRIPTION_ID`.
4. Ejecuta el workflow **Mock Cliente API** (Actions → Run workflow).

Al terminar, el endpoint queda en:

`https://<functionApp>.azurewebsites.net/api/cliente`
