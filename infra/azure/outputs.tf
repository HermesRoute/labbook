output "resource_group_name" {
  value = azurerm_resource_group.labbook.name
}

output "container_app_url" {
  value = azurerm_container_app.labbook.ingress[0].fqdn
}

output "container_app_environment_id" {
  value = azurerm_container_app_environment.labbook.id
}

output "cosmosdb_endpoint" {
  value = azurerm_cosmosdb_account.labbook.endpoint
}