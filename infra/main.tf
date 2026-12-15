terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}
provider "docker" {}
resource "docker_network" "caso" {
  name = "sem16-cotizasur-red"
}
resource "docker_volume" "datos" {
  name = "sem16-cotizasur-datos"
  lifecycle {
    prevent_destroy = true
  }
}
output "red" { value = docker_network.caso.name }
output "volumen" { value = docker_volume.datos.name }
