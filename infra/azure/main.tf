resource "azurerm_resource_group" "labbook" {
  name = "rg-${var.project}"
  location = var.location
}

resource "azurerm_log_analytics_workspace" "labbook" {
  name = "log-${var.project}"
  location = azurerm_resource_group.labbook.location
  resource_group_name = azurerm_resource_group.labbook.name
  sku = "PerGB2018"
  retention_in_days = 30
}

resource "azurerm_container_app_environment" "labbook" {
  name = "cae-${var.project}"
  resource_group_name = azurerm_resource_group.labbook.name
  location = azurerm_resource_group.labbook.location
  log_analytics_workspace_id = azurerm_log_analytics_workspace.labbook.id
  logs_destination = "log-analytics"
}

resource "azurerm_container_app" "labbook" {
  name = "ca-${var.project}"
  container_app_environment_id = azurerm_container_app_environment.labbook.id
  resource_group_name = azurerm_resource_group.labbook.name
  revision_mode = "Single"
  identity {
    type = "SystemAssigned"
  }
  ingress {
    external_enabled = true
    target_port = 8501
    transport = "auto"

    traffic_weight {
        percentage = 100
        latest_revision = true
    }

    ip_security_restriction {
      name             = "cloudflare-1"
      ip_address_range = "173.245.48.0/20"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-2"
      ip_address_range = "103.21.244.0/22"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-3"
      ip_address_range = "103.22.200.0/22"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-4"
      ip_address_range = "103.31.4.0/22"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-5"
      ip_address_range = "141.101.64.0/18"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-6"
      ip_address_range = "108.162.192.0/18"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-7"
      ip_address_range = "190.93.240.0/20"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-8"
      ip_address_range = "188.114.96.0/20"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-9"
      ip_address_range = "197.234.240.0/22"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-10"
      ip_address_range = "198.41.128.0/17"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-11"
      ip_address_range = "162.158.0.0/15"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-12"
      ip_address_range = "104.16.0.0/13"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-13"
      ip_address_range = "104.24.0.0/14"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-14"
      ip_address_range = "172.64.0.0/13"
      action           = "Allow"
    }
    ip_security_restriction {
      name             = "cloudflare-15"
      ip_address_range = "131.0.72.0/22"
      action           = "Allow"
    }
  }

  template {
    container {
        name = "labbook"
        image = "ghcr.io/hermesroute/labbook:latest"
        cpu = 0.25
        memory = "0.5Gi"

        env {
          name  = "DB_PATH"
          value = "/app/data/labbook.db"
        }
        env {
          name = "DB_BACKEND"
          value = "cosmos"
        }
        env {
          name = "COSMOS_ENDPOINT"
          value = azurerm_cosmosdb_account.labbook.endpoint
        }
        env {
          name = "COSMOS_KEY"
          secret_name = "cosmos-key"
        }
        env {
          name  = "AZURE_TENANT_ID"
          value = var.tenant_id
        }
        env {
          name  = "AZURE_CLIENT_ID"
          value = var.client_id
        }
        env {
          name        = "AZURE_CLIENT_SECRET"
          secret_name = "azure-client-secret"
        }
        env {
          name  = "REDIRECT_URI"
          value = "https://labbook.hermesroute.com"
        }
    }
  }

  secret {
    name = "azure-client-secret"
    key_vault_secret_id = azurerm_key_vault_secret.client_secret.id
    identity = "System"
  }
  secret {
    name = "cosmos-key"
    key_vault_secret_id = azurerm_key_vault_secret.cosmos_key.id
    identity = "System"
  }
}

resource "azurerm_cosmosdb_account" "labbook" {
  name = "cosmos-${var.project}"
  location = "eastus"
  resource_group_name = azurerm_resource_group.labbook.name
  offer_type = "Standard"
  free_tier_enabled = true
  kind = "GlobalDocumentDB"
  consistency_policy {
    consistency_level = "Session"
  }
  geo_location {
    location = "eastus"
    failover_priority = 0
  }
}

resource "azurerm_cosmosdb_sql_database" "labbook" {
  name = "labbook"
  resource_group_name = azurerm_resource_group.labbook.name
  account_name = azurerm_cosmosdb_account.labbook.name
}

resource "azurerm_cosmosdb_sql_container" "sessions" {
  name = "sessions"
  resource_group_name = azurerm_resource_group.labbook.name
  account_name = azurerm_cosmosdb_account.labbook.name
  database_name = azurerm_cosmosdb_sql_database.labbook.name
  partition_key_paths = ["/type"]
}

resource "azurerm_cosmosdb_sql_container" "certs" {
  name = "certs"
  resource_group_name = azurerm_resource_group.labbook.name
  account_name = azurerm_cosmosdb_account.labbook.name
  database_name = azurerm_cosmosdb_sql_database.labbook.name
  partition_key_paths = ["/status"]
}

resource "azurerm_cosmosdb_sql_container" "projects" {
  name = "projects"
  resource_group_name = azurerm_resource_group.labbook.name
  account_name = azurerm_cosmosdb_account.labbook.name
  database_name = azurerm_cosmosdb_sql_database.labbook.name
  partition_key_paths = ["/status"]
}

data "azurerm_client_config" "current" {}

resource "azurerm_key_vault" "labbook" {
  name = "kv-${var.project}"
  location = azurerm_resource_group.labbook.location
  resource_group_name = azurerm_resource_group.labbook.name
  tenant_id = data.azurerm_client_config.current.tenant_id
  sku_name = "standard"
  rbac_authorization_enabled = true
  soft_delete_retention_days = 7
  purge_protection_enabled = false
}

resource "azurerm_role_assignment" "terraform_kv_admin" {
  scope = azurerm_key_vault.labbook.id
  role_definition_name = "Key Vault Secrets Officer"
  principal_id = data.azurerm_client_config.current.object_id
}

resource "azurerm_role_assignment" "app_kv_reader" {
  scope = azurerm_key_vault.labbook.id
  role_definition_name = "Key Vault Secrets User"
  principal_id = azurerm_container_app.labbook.identity[0].principal_id
}

resource "azurerm_key_vault_secret" "cosmos_key" {
  name = "cosmos-key"
  value = azurerm_cosmosdb_account.labbook.primary_key
  key_vault_id = azurerm_key_vault.labbook.id
  depends_on = [azurerm_role_assignment.terraform_kv_admin]
}

resource "azurerm_key_vault_secret" "client_secret" {
  name = "azure-client-secret"
  value = var.client_secret
  key_vault_id = azurerm_key_vault.labbook.id
  depends_on = [azurerm_role_assignment.terraform_kv_admin]
}

resource "azurerm_storage_account" "functions" {
  name = "stlabbookfunc"
  resource_group_name = azurerm_resource_group.labbook.name
  location = var.functions_location
  account_tier = "Standard"
  account_replication_type = "LRS"
}

resource "azurerm_service_plan" "functions" {
  name = "EastUSLinuxDynamicPlan"
  resource_group_name = azurerm_resource_group.labbook.name
  location = var.functions_location
  os_type = "Linux"
  sku_name = "Y1"
}

resource "azurerm_key_vault_secret" "function_api_key" {
  name = "function-api-key"
  value = var.function_api_key
  key_vault_id = azurerm_key_vault.labbook.id
  depends_on = [azurerm_role_assignment.terraform_kv_admin]
}

resource "azurerm_key_vault_secret" "discord_webhook_url" {
  name = "discord-webhook-url"
  value = var.discord_webhook_url
  key_vault_id = azurerm_key_vault.labbook.id
  depends_on = [azurerm_role_assignment.terraform_kv_admin]
}

resource "azurerm_role_assignment" "func_kv_reader" {
  scope = azurerm_key_vault.labbook.id
  role_definition_name = "Key Vault Secrets User"
  principal_id = azurerm_linux_function_app.labbook.identity[0].principal_id
}

resource "azurerm_linux_function_app" "labbook" {
  name = "func-${var.project}"
  resource_group_name = azurerm_resource_group.labbook.name
  location = var.functions_location
  storage_account_name = azurerm_storage_account.functions.name
  storage_account_access_key = azurerm_storage_account.functions.primary_access_key
  service_plan_id = azurerm_service_plan.functions.id

  identity {
    type = "SystemAssigned"
  }

  site_config {
    ip_restriction_default_action = "Deny"

    ip_restriction {
      name       = "cloudflare-1"
      ip_address = "173.245.48.0/20"
      action     = "Allow"
      priority   = 100
    }
    ip_restriction {
      name       = "cloudflare-2"
      ip_address = "103.21.244.0/22"
      action     = "Allow"
      priority   = 101
    }
    ip_restriction {
      name       = "cloudflare-3"
      ip_address = "103.22.200.0/22"
      action     = "Allow"
      priority   = 102
    }
    ip_restriction {
      name       = "cloudflare-4"
      ip_address = "103.31.4.0/22"
      action     = "Allow"
      priority   = 103
    }
    ip_restriction {
      name       = "cloudflare-5"
      ip_address = "141.101.64.0/18"
      action     = "Allow"
      priority   = 104
    }
    ip_restriction {
      name       = "cloudflare-6"
      ip_address = "108.162.192.0/18"
      action     = "Allow"
      priority   = 105
    }
    ip_restriction {
      name       = "cloudflare-7"
      ip_address = "190.93.240.0/20"
      action     = "Allow"
      priority   = 106
    }
    ip_restriction {
      name       = "cloudflare-8"
      ip_address = "188.114.96.0/20"
      action     = "Allow"
      priority   = 107
    }
    ip_restriction {
      name       = "cloudflare-9"
      ip_address = "197.234.240.0/22"
      action     = "Allow"
      priority   = 108
    }
    ip_restriction {
      name       = "cloudflare-10"
      ip_address = "198.41.128.0/17"
      action     = "Allow"
      priority   = 109
    }
    ip_restriction {
      name       = "cloudflare-11"
      ip_address = "162.158.0.0/15"
      action     = "Allow"
      priority   = 110
    }
    ip_restriction {
      name       = "cloudflare-12"
      ip_address = "104.16.0.0/13"
      action     = "Allow"
      priority   = 111
    }
    ip_restriction {
      name       = "cloudflare-13"
      ip_address = "104.24.0.0/14"
      action     = "Allow"
      priority   = 112
    }
    ip_restriction {
      name       = "cloudflare-14"
      ip_address = "172.64.0.0/13"
      action     = "Allow"
      priority   = 113
    }
    ip_restriction {
      name       = "cloudflare-15"
      ip_address = "131.0.72.0/22"
      action     = "Allow"
      priority   = 114
    }

    application_stack {
      python_version = "3.11"
    }
  }

  app_settings = { 
    COSMOS_ENDPOINT = azurerm_cosmosdb_account.labbook.endpoint
    COSMOS_KEY = "@Microsoft.KeyVault(SecretUri=${azurerm_key_vault_secret.cosmos_key.id})"
    FUNCTION_API_KEY = "@Microsoft.KeyVault(SecretUri=${azurerm_key_vault_secret.function_api_key.id})"
    DISCORD_WEBHOOK_URL = "@Microsoft.KeyVault(SecretUri=${azurerm_key_vault_secret.discord_webhook_url.id})"
   }
}