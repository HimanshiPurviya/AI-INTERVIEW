import ast
from typing import List, Tuple

def cyclomatic_complexity(node: ast.AST) -> int:
    # Extremely simplified CC estimation
    complexity = 1
    for child in ast.walk(node):
        if isinstance(child, (ast.If, ast.For, ast.While, ast.And, ast.Or, ast.Try, ast.With, ast.BoolOp)):
            complexity += 1
    return complexity

def analyze_python_code(code: str) -> dict:
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {"ok": False, "error": f"SyntaxError: {e}"}

    functions: List[Tuple[str, int]] = []
    classes: List[str] = []
    total_cc = 0
    fn_count = 0

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            cc = cyclomatic_complexity(node)
            total_cc += cc
            fn_count += 1
            functions.append((node.name, cc))
        elif isinstance(node, ast.ClassDef):
            classes.append(node.name)

    avg_cc = (total_cc / fn_count) if fn_count else 1
    return {
        "ok": True,
        "functions": functions,
        "classes": classes,
        "fn_count": fn_count,
        "avg_cc": avg_cc,
    }

def generate_questions_from_analysis(analysis: dict) -> List[Tuple[str, str]]:
    questions = []
    if not analysis.get("ok"):
        questions.append(("code_0", "Your code failed to parse. How would you diagnose and fix syntax errors efficiently?"))
        return questions

    fn_count = analysis.get("fn_count", 0)
    avg_cc = analysis.get("avg_cc", 1)
    functions = analysis.get("functions", [])

    if fn_count == 0:
        questions.append(("code_1", "I didn't see any functions. Why might organizing logic into functions help here?"))
    else:
        questions.append(("code_2", f"I see {fn_count} function(s). How would you test them thoroughly?"))
        if avg_cc > 5:
            questions.append(("code_3", f"Average cyclomatic complexity looks high ({avg_cc:.1f}). How would you refactor to reduce complexity?"))
        else:
            questions.append(("code_4", f"Complexity looks manageable (avg ~{avg_cc:.1f}). Where could you still simplify?"))

        # Pick the most complex function and ask about it
        if functions:
            most_complex = max(functions, key=lambda x: x[1])
            questions.append(("code_5", f"Function `{most_complex[0]}` seems complex (CC={most_complex[1]}). Can you explain its logic and potential edge cases?"))

    if analysis.get("classes"):
        questions.append(("code_6", f"I see classes: {', '.join(analysis['classes'])}. Why did you choose classes vs. plain functions?"))

    return questions