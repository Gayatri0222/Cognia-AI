
import ast
import re


def extract_python_code(response):
    """Extract Python code blocks from an LLM response."""

    pattern = r"```python\s*(.*?)```"

    return re.findall(pattern, response, re.IGNORECASE | re.DOTALL)


def validate_python_code(response):
    """
    Check the syntax of Python code blocks.
    This does not verify logical correctness.
    """

    code_blocks = extract_python_code(response)

    if not code_blocks:
        return True, "No Python code block found."

    for code in code_blocks:
        try:
            ast.parse(code)
        except SyntaxError as error:
            return False, (
                f"Python syntax error: {error}\n"
                f"Extracted code:\n{code}"
            )
    return True, "Python syntax is valid."
