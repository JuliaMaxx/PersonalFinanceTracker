variable "render_api_key" {
  type      = string
  sensitive = true
}
variable "render_owner_id" {
  type = string
}
variable "django_secret_key" {
  type      = string
  sensitive = true
}
variable "ghcr_image" {
  type = string
}
variable "image_tag" {
  type    = string
  default = "lab-v1"
}
variable "registry_credential_id" {
  type    = string
  default = null
}
variable "project_name" {
  type    = string
  default = "pft-lab"
}
variable "region" {
  type    = string
  default = "frankfurt"
}
variable "db_plan" {
  type    = string
  default = "basic_256mb"
}
variable "web_plan" {
  type    = string
  default = "starter"
}
variable "lab_version" {
  type    = string
  default = "v1"
}
