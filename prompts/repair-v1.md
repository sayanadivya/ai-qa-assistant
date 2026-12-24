# repair-v1 (one repair retry max)

The previous output failed schema validation with errors: {{errors}}
Return corrected JSON only, matching schemas/generation.schema.json.
Do not add new cases, claims, or coverage tags. If correction is
impossible, return the same structure with open_questions explaining why.
