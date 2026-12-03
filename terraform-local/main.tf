terraform {
  required_version = ">= 1.5.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

variable "project_name" {
  description = "Name prefix used for Docker resources."
  type        = string
  default     = "personal-finance-tracker"
}

variable "app_port" {
  description = "Host port exposed for the Django application."
  type        = number
  default     = 8001
}

variable "db_name" {
  description = "PostgreSQL database name."
  type        = string
  default     = "finance_tracker"
}

variable "db_user" {
  description = "PostgreSQL database user."
  type        = string
  default     = "finance_user"
}

variable "db_password" {
  description = "PostgreSQL database password."
  type        = string
  sensitive   = true
  default     = "local_dev_password"
}

resource "docker_network" "app_network" {
  name = "${var.project_name}-network"
}

resource "docker_volume" "postgres_data" {
  name = "${var.project_name}-postgres-data"
}

resource "docker_image" "postgres" {
  name = "postgres:16"
}

resource "docker_image" "app" {
  name = "${var.project_name}:latest"

  build {
    context    = "${path.module}/../personal_finance_tracker"
    dockerfile = "Dockerfile"
  }
}

resource "docker_container" "db" {
  name  = "${var.project_name}-db"
  image = docker_image.postgres.image_id

  restart = "unless-stopped"

  env = [
    "POSTGRES_DB=${var.db_name}",
    "POSTGRES_USER=${var.db_user}",
    "POSTGRES_PASSWORD=${var.db_password}"
  ]

  networks_advanced {
    name = docker_network.app_network.name
  }

  volumes {
    volume_name    = docker_volume.postgres_data.name
    container_path = "/var/lib/postgresql/data"
  }

  healthcheck {
    test     = ["CMD-SHELL", "pg_isready -U ${var.db_user} -d ${var.db_name}"]
    interval = "5s"
    timeout  = "5s"
    retries  = 10
  }
}

resource "docker_container" "web" {
  name  = "${var.project_name}-web"
  image = docker_image.app.image_id

  restart = "unless-stopped"

  env = [
    "POSTGRES_DB=${var.db_name}",
    "POSTGRES_USER=${var.db_user}",
    "POSTGRES_PASSWORD=${var.db_password}",
    "POSTGRES_HOST=${docker_container.db.name}",
    "POSTGRES_PORT=5432"
  ]

  ports {
    internal = 8000
    external = var.app_port
    ip       = "0.0.0.0"
  }

  networks_advanced {
    name = docker_network.app_network.name
  }

  depends_on = [docker_container.db]
}
