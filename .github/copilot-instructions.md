# Copilot Instructions

- When editing Python files, always assign explicit types to variables, function arguments, and return values.
- Use the shared `_types/types.py` aliases whenever working with Appium driver or element objects.
- Never use `Any` for driver, element, or XML-related types. Existing runtime or import-based types must be preserved.
- If a true type cannot be imported, use a concrete fallback such as `object` only in the `_types` module, not in application code.
- Ensure Appium driver and element types are applied consistently throughout helper and parser modules.
