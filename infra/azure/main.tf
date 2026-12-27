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
          value = "https://labbook-azure.hermesroute.com"
        }
    }
  }

  secret {
    name = "azure-client-secret"
    value = var.client_secret
  }
  secret {
    name = "cosmos-key"
    value = azurerm_cosmosdb_account.labbook.primary_key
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