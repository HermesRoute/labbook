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