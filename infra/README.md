# Azure Deployment Notes

This repo deploys to Azure Container Apps using GitHub Actions OIDC.

## Required GitHub Secrets

- `AZURE_CLIENT_ID`
- `AZURE_TENANT_ID`
- `AZURE_SUBSCRIPTION_ID`

## Required GitHub Variables

- `AZURE_RESOURCE_GROUP`
- `AZURE_LOCATION`
- `AZURE_CONTAINER_APP_NAME`
- `AZURE_ACR_NAME`

## Manual Deploy Check

```bash
az login
az group create --name <rg> --location <location>
az deployment group create \
  --resource-group <rg> \
  --template-file infra/main.bicep \
  --parameters location=<location> containerAppName=<app-name> containerRegistryName=<acr-name>
```
