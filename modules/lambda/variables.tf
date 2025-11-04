variable "runtime" {}
variable "memory_size" {}
variable "timeout" {}
variable "s3_key" {}
variable "role" {}
variable "handler" {}
variable "source_code_path" {}
variable "s3_bucket" {}
variable "function_name" {}
variable "created_by" {}
variable "layers" {
  type    = list(string)
  default = null
}
variable "permissions_boundary" {}
variable "env_vars" {
  type = map(string)
  default = null
}

