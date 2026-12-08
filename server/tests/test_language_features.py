import unittest

from lexer import Lexer
from parser import Parser
from scope import FUNCIONES_NATIVAS, generate_scope_from_ast
from types_inference import TYPE_CACHE, inferences_type


class LanguageFeatureTests(unittest.TestCase):
    def infer_assignment(self, source: str) -> str:
        TYPE_CACHE.clear()
        tokens = Lexer(source).tokenize()
        ast, _, _ = Parser(tokens).parse_program()
        scope = generate_scope_from_ast(ast["program"])
        return str(inferences_type(ast["program"][0]["value"], scope))

    def test_lists_ranges_null_and_empty_set(self) -> None:
        self.assertEqual(self.infer_assignment("items = [1, 2]"), "list<number{1, 2}>")
        self.assertEqual(self.infer_assignment("items = 1..5:2"), "set<number>")
        self.assertEqual(self.infer_assignment("value = null"), "null")
        self.assertEqual(self.infer_assignment("value = \u2205"), "set<any>")

    def test_list_indexing_and_collection_builtins(self) -> None:
        self.assertEqual(self.infer_assignment("value = [1, 2][0]"), "number{1, 2}")
        self.assertEqual(self.infer_assignment("value = max([1, 2])"), "number{1, 2}")
        self.assertEqual(self.infer_assignment("value = min((1, 2))"), "number{1, 2}")
        self.assertEqual(self.infer_assignment("value = max({1, 2})"), "number{1, 2}")
        self.assertEqual(self.infer_assignment("value = [1] * 2"), "list<number{1}>")
        self.assertEqual(self.infer_assignment("value = 1 \u2208 [1, 2]"), "bool")
        concatenated = self.infer_assignment("value = [1] + [true]")
        self.assertTrue(concatenated.startswith("list<"))
        self.assertIn("number", concatenated)
        self.assertIn("bool", concatenated)

    def test_list_iteration_variable_type(self) -> None:
        TYPE_CACHE.clear()
        source = "\u2200item \u2208 [1, 2] do { result = item }"
        ast, _, _ = Parser(Lexer(source).tokenize()).parse_program()
        scope = generate_scope_from_ast(ast["program"])
        item_value = scope.children[0].variables["item"]["value"]
        self.assertEqual(str(inferences_type(item_value, scope.children[0])), "number{1, 2}")

        TYPE_CACHE.clear()
        source = "\u2200(x, y) \u2208 {(1, \"a\")} do { result = x }"
        ast, _, _ = Parser(Lexer(source).tokenize()).parse_program()
        scope = generate_scope_from_ast(ast["program"])
        self.assertEqual(
            str(inferences_type(scope.children[0].variables["x"]["value"], scope.children[0])),
            "number{1}",
        )
        self.assertEqual(
            str(inferences_type(scope.children[0].variables["y"]["value"], scope.children[0])),
            'text{"a"}',
        )

    def test_symbolic_values_and_operations(self) -> None:
        self.assertEqual(self.infer_assignment("value = @Scalar"), "expresion")
        self.assertEqual(self.infer_assignment("value = @Bool"), "abool")
        self.assertEqual(self.infer_assignment("value = @Set"), "abstractset")
        self.assertEqual(
            self.infer_assignment("value = @Tuple(x, y)"),
            "tuple<expresion, expresion>",
        )
        self.assertEqual(self.infer_assignment("value = @Scalar + 1"), "expresion")
        self.assertEqual(
            self.infer_assignment("value = @Bool \u2227 true"),
            "abool",
        )
        self.assertEqual(
            self.infer_assignment("value = @Set \u222a @Set"),
            "abstractset",
        )

    def test_math_builtins_are_available_and_typed(self) -> None:
        functions = (
            "sin", "cos", "tan", "cot", "sec", "csc",
            "arcsin", "arccos", "arctan", "arccot", "arcsec", "arccsc",
            "sinh", "cosh", "tanh", "coth", "sech", "csch",
            "arcsinh", "arccosh", "arctanh", "arccoth", "arcsech", "arccsch",
            "ln", "exp", "sqrt", "floor", "ceil",
        )
        for name in functions:
            with self.subTest(function=name):
                self.assertEqual(self.infer_assignment(f"value = {name}(1)"), "number")
                self.assertIn(name, FUNCIONES_NATIVAS)

        self.assertEqual(self.infer_assignment("value = rand(1, 2)"), "number")
        self.assertEqual(self.infer_assignment("value = simplify(@Scalar)"), "expresion")

    def test_nabla_subset_and_vector_matrix_operations(self) -> None:
        self.assertEqual(self.infer_assignment("value = 1 + 2"), "number")
        self.assertEqual(
            self.infer_assignment("value = \u2207(5, (x, y))"),
            "tuple<number, number>",
        )
        self.assertEqual(
            self.infer_assignment("value = \u2207((1, 2), (x, y))"),
            "number",
        )
        self.assertEqual(
            self.infer_assignment("value = \u2207(x^2 + y^2, (x, y))"),
            "tuple<expresion, expresion>",
        )
        self.assertEqual(
            self.infer_assignment("value = \u2207((x, y), (x, y))"),
            "expresion",
        )
        self.assertEqual(self.infer_assignment("value = {1, 2} \u2282 {1, 2, 3}"), "bool")
        self.assertEqual(self.infer_assignment("value = (1, 2) \u2219 (3, 4)"), "number")
        self.assertEqual(
            self.infer_assignment("value = (1, 2, 3) \u2a09 (4, 5, 6)"),
            "tuple<number, number, number>",
        )
        self.assertEqual(
            self.infer_assignment("value = (1, 2) + (3, 4)"),
            "tuple<number, number>",
        )
        self.assertEqual(
            self.infer_assignment("value = (1, 2) * 3"),
            "tuple<number, number>",
        )
        self.assertEqual(
            self.infer_assignment("value = ((1, 2), (3, 4)) \u2a09 ((1, 2), (3, 4))"),
            "tuple<tuple<number, number>, tuple<number, number>>",
        )

    def test_vector_norm_and_matrix_determinant_inference(self) -> None:
        self.assertEqual(self.infer_assignment("value = ||(3, 4)||"), "number")
        self.assertEqual(
            self.infer_assignment("value = ||@Tuple(x, y)||"),
            "expresion",
        )
        self.assertEqual(
            self.infer_assignment("value = det(((1, 2), (3, 4)))"),
            "number",
        )
        self.assertEqual(
            self.infer_assignment("value = det(((@Scalar, 0), (0, @Scalar)))"),
            "expresion",
        )
        self.assertEqual(
            self.infer_assignment("value = det(((1, 2, 3), (4, 5, 6)))"),
            "error",
        )

    def test_eval_accepts_multiple_substitutions(self) -> None:
        self.assertEqual(
            self.infer_assignment("value = eval('x^2 + y^2', x=2, y=3)"),
            "expresion",
        )
        self.assertEqual(
            self.infer_assignment("value = eval(eval('x + y', x=2), y=3)"),
            "expresion",
        )
        parser = Parser(Lexer("value = eval('x + y', x=2, y=3)").tokenize())
        ast, _, _ = parser.parse_program()
        substitutions = ast["program"][0]["value"]["substitutions"]
        self.assertEqual([item["var"] for item in substitutions], ["x", "y"])

    def test_symbolic_variables_have_local_lsp_scope(self) -> None:
        for source in (
            "value = \u2207(x^2, (x,))",
            "value = d(x^2)/dx",
        ):
            with self.subTest(source=source):
                parser = Parser(Lexer(source).tokenize())
                ast, usages, mini_scopes = parser.parse_program()
                scope = generate_scope_from_ast(ast["program"], mini_scopes)
                variable_use = next(use for use in usages if use["name"] == "x")
                use_scope = scope.buscar_scope(
                    row=variable_use["fila"],
                    col=variable_use["columna"],
                )
                self.assertIsNotNone(use_scope)
                self.assertIsNotNone(use_scope.buscar_simbolo("x"))

    def test_extended_builtin_catalog_and_return_types(self) -> None:
        expected = {
            "random": "number",
            "abs": "number",
            "round": "number",
            "trunc": "number",
            "sign": "number",
            "log": "number",
            "degrees": "number",
            "radians": "number",
            "hypot": "number",
            "factorial": "number",
            "gcd": "number",
            "lcm": "number",
            "is_even": "bool",
            "is_odd": "bool",
            "length": "number",
            "char_at": "text",
            "substring": "text",
            "contains": "bool",
            "starts_with": "bool",
            "ends_with": "bool",
            "upper": "text",
            "lower": "text",
            "trim": "text",
            "replace": "text",
            "split": "list<text>",
            "join": "text",
        }
        examples = {
            "random": "random()",
            "abs": "abs(-1)",
            "round": "round(1.2)",
            "trunc": "trunc(1.2)",
            "sign": "sign(-1)",
            "log": "log(8, 2)",
            "degrees": "degrees(1)",
            "radians": "radians(1)",
            "hypot": "hypot(3, 4)",
            "factorial": "factorial(5)",
            "gcd": "gcd(12, 8)",
            "lcm": "lcm(12, 8)",
            "is_even": "is_even(2)",
            "is_odd": "is_odd(3)",
            "length": 'length("heza")',
            "char_at": 'char_at("heza", 0)',
            "substring": 'substring("heza", 0, 2)',
            "contains": 'contains("heza", "ez")',
            "starts_with": 'starts_with("heza", "he")',
            "ends_with": 'ends_with("heza", "za")',
            "upper": 'upper("heza")',
            "lower": 'lower("HEZA")',
            "trim": 'trim(" heza ")',
            "replace": 'replace("heza", "e", "a")',
            "split": 'split("a,b", ",")',
            "join": 'join(",", ["a", "b"])',
        }
        for name, result_type in expected.items():
            with self.subTest(function=name):
                self.assertIn(name, FUNCIONES_NATIVAS)
                self.assertEqual(
                    self.infer_assignment(f"value = {examples[name]}"),
                    result_type,
                )
        self.assertIn("choice", FUNCIONES_NATIVAS)
        self.assertEqual(self.infer_assignment("value = choice([1, 2])"), "number{1, 2}")

    def test_completion_replaces_existing_names_without_duplicate_syntax(self) -> None:
        from server import _function_completion_item, _object_completion_item

        existing_call = _function_completion_item(
            "out",
            {"params": ["msg"]},
            'print("hola")',
            row=2,
            character=5,
        )
        self.assertEqual(existing_call.text_edit.new_text, "out")
        self.assertEqual(existing_call.text_edit.range.start.character, 0)
        self.assertEqual(existing_call.text_edit.range.end.character, 5)

        existing_declaration = _function_completion_item(
            "out",
            {"params": ["msg"]},
            "print(msg) = msg",
            row=0,
            character=5,
        )
        self.assertEqual(existing_declaration.text_edit.new_text, "out")

        new_call = _function_completion_item(
            "out",
            {"params": ["msg"]},
            "ou",
            row=0,
            character=2,
        )
        self.assertEqual(new_call.text_edit.new_text, "out(${1:msg})")
        self.assertEqual(new_call.text_edit.range.end.character, 2)

        existing_initializer = _object_completion_item(
            "Point",
            {"attributes": {"x": {}, "y": {}}},
            "Point{x = 1}",
            row=0,
            character=5,
        )
        self.assertEqual(existing_initializer.text_edit.new_text, "Point")

        new_initializer = _object_completion_item(
            "Point",
            {"attributes": {"x": {}, "y": {}}},
            "Poi",
            row=0,
            character=3,
        )
        self.assertEqual(new_initializer.text_edit.new_text, "Point {\n\tx = ${1:x},\n\ty = ${2:y}\n}")


if __name__ == "__main__":
    unittest.main()
