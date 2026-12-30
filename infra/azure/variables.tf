variable "subscription_id" {
  type = string
  description = "Azure Subscription ID"
  sensitive = true
}

variable "location" {
  type = string
  default = "northeurope"
  description = "Azure region for all resources"
}

variable "project" {
  type = string
  default = "labbook"
  description = "Project name used in resource naming"
}

variable "tenant_id" {
  type = string
  description = "Entra ID tenant ID"
  sensitive = true
}

variable "client_id" {
  type = string
  description = "Entra ID app client ID"
  sensitive = true
}

variable "client_secret" {
  type = string
  description = "Entra ID app client secret"
  sensitive = true
}

variable "functions_location" {
  type = string
  default = "eastus"
  description = "Azure region for the Functions App (may differ from main location due to quota)"
}

variable "function_api_key" {
  type = string
  description = "Azure function API key"
  sensitive = true
}

variable "discord_webhook_url" {
  type = string
  description = "Discord webhook url"
  sensitive = true
}