variable "enviornment" {
  description = "Name of the Enviornment i.e prod or nonprod"
  default = "prod"
}
variable "permissions_boundary"{default = ""}
variable "admin_bucket" {
description = "Name of the Bucket where Lambda Code will be stored"
default = ""
}