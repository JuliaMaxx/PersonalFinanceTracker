terraform {
  required_version = ">= 1.6.0, < 2.0.0"
  required_providers {
    render = {
      source  = "render-oss/render"
      version = "1.9.1"
    }
  }
}
provider "render" {
  api_key                    = var.render_api_key
  owner_id                   = var.render_owner_id
  wait_for_deploy_completion = true
}
resource "render_postgres" "db" {
  name          = "${var.project_name}-db"
  plan          = var.db_plan
  region        = var.region
  version       = "16"
  database_name = "finance_tracker"
  database_user = "finance_user"
  ip_allow_list = []
}
resource "render_web_service" "web" {
  name   = var.project_name
  plan   = var.web_plan
  region = var.region
  runtime_source = {
    image = {
      image_url              = var.ghcr_image
      tag                    = var.image_tag
      registry_credential_id = var.registry_credential_id
    }
  }
  health_check_path  = "/health/ready/"
  pre_deploy_command = "python manage.py migrate --noinput"
  env_vars = {
    DATABASE_URL                = { value = render_postgres.db.connection_info.internal_connection_string }
    DJANGO_SECRET_KEY           = { value = var.django_secret_key }
    DJANGO_ALLOWED_HOSTS        = { value = ".onrender.com,localhost,127.0.0.1" }
    DJANGO_CSRF_TRUSTED_ORIGINS = { value = "https://*.onrender.com" }
    LAB_VERSION                 = { value = var.lab_version }
  }
}
output "web_url" { value = render_web_service.web.url }
output "database_id" { value = render_postgres.db.id }
