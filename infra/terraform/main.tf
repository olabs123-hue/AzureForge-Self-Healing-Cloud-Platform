terraform {
  required_version = ">= 1.6.0"
  required_providers {
    azurerm = { source = "hashicorp/azurerm", version = "~> 4.0" }
  }
}
provider "azurerm" { features {} }
variable "location" { type = string; default = "uksouth" }
variable "prefix" { type = string; default = "azurescale-demo" }
variable "ssh_public_key" { type = string }
resource "azurerm_resource_group" "main" {
  name = "${var.prefix}-rg"
  location = var.location
}
resource "azurerm_container_registry" "main" {
  name = replace("${var.prefix}registry", "-", "")
  resource_group_name = azurerm_resource_group.main.name
  location = azurerm_resource_group.main.location
  sku = "Basic"
  admin_enabled = false
}
resource "azurerm_kubernetes_cluster" "main" {
  name = "${var.prefix}-aks"
  location = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  dns_prefix = var.prefix
  default_node_pool { name = "system"; node_count = 1; vm_size = "Standard_D2s_v3" }
  identity { type = "SystemAssigned" }
  linux_profile {
    admin_username = "azureuser"
    ssh_key { key_data = var.ssh_public_key }
  }
}
resource "azurerm_role_assignment" "acr_pull" {
  scope = azurerm_container_registry.main.id
  role_definition_name = "AcrPull"
  principal_id = azurerm_kubernetes_cluster.main.kubelet_identity[0].object_id
}
output "registry_login_server" { value = azurerm_container_registry.main.login_server }
output "aks_name" { value = azurerm_kubernetes_cluster.main.name }
