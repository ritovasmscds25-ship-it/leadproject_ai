# Prompt design

Both variants receive only one synthetic turn, including any supplied form budget. The system instructions in v1.txt request minimal factual output. v2.txt adds examples for shorthand, mixed languages, contradictions and negation. Both use the strict JSON schema in schema.json generated from qualification.Extraction. An omitted field means unknown. A list permits exact quotes and rejection of duplicate fields. The validator requires a substring in the input, integer amounts and days, permitted service and authority values and verbatim copied contact strings. Recognised numeric evidence must agree with the deterministic normaliser. A quote alone cannot prove semantic correctness.

On failure the same system prompt gets this exact suffix for up to two further attempts.

> Previous answer failed validation. Check exact quotes, allowed values and integer units.

Invalid completions and provider errors are never echoed into prompts or saved verbatim. The application records accepted structured facts, field evidence, version and error type. The provider has no tools. Rules determine every action and template. Earlier facts persist in CRM and explicit later values replace them. No dataset labels enter the request. Run python export_schema.py after a schema change and run the adapter contract test.

A service phrase such as `website redesign` is normalised to a single known service only if the phrase appears in the supplied quote and matches exactly one service. Ambiguous phrases trigger repair.

Local Qwen uses the same v1 and v2 instructions with a shared [format example](local.txt) appended to both. The example shows how to omit missing fields and preserve exact quotes. Ollama receives the Pydantic schema as its output format. The application validates the result and retries invalid output twice before human review.

