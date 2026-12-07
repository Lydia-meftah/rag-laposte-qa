// Minimal Azure footprint for the RAG stack:
//   - Azure OpenAI (chat + embeddings deployments)
//   - Azure AI Search (managed vector store, replaces the in-process FAISS index)
// The app itself is hosted on Azure Container Apps (see infra/azure/README.md).
//
// Deploy:
//   az group create -n rg-rag-laposte -l francecentral
//   az deployment group create -g rg-rag-laposte -f infra/azure/main.bicep

@description('Location for all resources.')
param location string = resourceGroup().location

@description('Globally-unique suffix for resource names.')
param suffix string = uniqueString(resourceGroup().id)

param openAiName string = 'oai-rag-${suffix}'
param searchName string = 'srch-rag-${suffix}'

resource openai 'Microsoft.CognitiveServices/accounts@2024-10-01' = {
  name: openAiName
  location: location
  kind: 'OpenAI'
  sku: { name: 'S0' }
  properties: {
    customSubDomainName: openAiName
    publicNetworkAccess: 'Enabled'
  }
}

resource chat 'Microsoft.CognitiveServices/accounts/deployments@2024-10-01' = {
  parent: openai
  name: 'gpt-4o-mini'
  sku: { name: 'Standard', capacity: 20 }
  properties: {
    model: { format: 'OpenAI', name: 'gpt-4o-mini', version: '2024-07-18' }
  }
}

resource embeddings 'Microsoft.CognitiveServices/accounts/deployments@2024-10-01' = {
  parent: openai
  name: 'text-embedding-3-small'
  dependsOn: [ chat ]
  sku: { name: 'Standard', capacity: 20 }
  properties: {
    model: { format: 'OpenAI', name: 'text-embedding-3-small', version: '1' }
  }
}

resource search 'Microsoft.Search/searchServices@2024-06-01-preview' = {
  name: searchName
  location: location
  sku: { name: 'basic' }
  properties: {
    replicaCount: 1
    partitionCount: 1
    semanticSearch: 'free'
  }
}

output openAiEndpoint string = openai.properties.endpoint
output searchEndpoint string = 'https://${searchName}.search.windows.net'
