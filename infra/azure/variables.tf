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
  type        = string
  description = "Entra ID tenant ID"
  sensitive   = true
}

variable "client_id" {
  type        = string
  description = "Entra ID app client ID"
  sensitive   = true
}

variable "client_secret" {
  type        = string
  description = "Entra ID app client secret"
  sensitive   = true
}