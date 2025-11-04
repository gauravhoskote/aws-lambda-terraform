
variable "claude_model_arn" {
    default = "arn:aws:bedrock:us-east-1:363145861140:inference-profile/us.anthropic.claude-3-5-sonnet-20240620-v1:0"
    type = string
}

variable "ai_inference_profile_name" {
    type = string
}

variable "description" {
    default = "Data knights Bedrock Model cost tracking"
    type = string
}


variable "tags" {
}
