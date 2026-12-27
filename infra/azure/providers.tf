terraform {
    required_version = "=1.17.3"

    required_providers {
        azurerm = {
            source = "hashicorp/azurerm"
            version = "~> 5.16.0"
        }
    }

    backend "azurerm" {
      resource_group_name = "rg-labbook-state"
      storage_account_name = "stlabbooktfstate"
      container_name = "tfstate"
      key = "labbook.tfstate"
    }
}

provider "azurerm" {
    features {
        key_vault {
          purge_soft_delete_on_destroy = true
        }
    }
    subscription_id = var.subscription_id
}