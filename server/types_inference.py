from scope import Scope
from types_models import *

NUMBER = "number"
TEXT = "text"
FUNCTION = "fun"
SET = "set"
LIST = "list"
INFINITE = "inf"
TUPLE = "tuple"
OBJECT = "object"
NULL = "null"
REFERENCE = "ref"
BOOLEAN = "bool"
ABOOL = "abool"
ABSTRACT_SET = "abstractset"
INDETERMINATE = "nah"
EXPRESION = "expresion"
ERROR = "error"
UNKNOW = "any"

AVAILABLE_TYPES = [
    NUMBER,
    TEXT,
    FUNCTION,
    SET,
    LIST,
    INFINITE,
    TUPLE,
    NULL,
    REFERENCE,
    BOOLEAN,
    ABOOL,
    ABSTRACT_SET,
    INDETERMINATE,
    EXPRESION
]

BINARY_OPERATIONS = [
    "add", "sub", "mul", "div", "mod", "pow", "and", "or", "then", 
    "equal", "nEqual", "greater", "less", "greaterEqual", "lessEqual", 
    "in", "notin", "del", "subset", "union", "inter", "symDiff", "cross", "dot"
]

UNARY_OPERATIONS = ["not", "pos", "neg", "fact", "sqrt"]

TYPE_BINARY_MATRIX = {
    ('add', NUMBER, NUMBER): BaseType(NUMBER),
    ('sub', NUMBER, NUMBER): BaseType(NUMBER),
    ('mul', NUMBER, NUMBER): BaseType(NUMBER),
    ('div', NUMBER, NUMBER): BaseType(NUMBER),
    ('mod', NUMBER, NUMBER): BaseType(NUMBER),
    ('pow', NUMBER, NUMBER): BaseType(NUMBER),
    ('and', NUMBER, NUMBER): BaseType(BOOLEAN),
    ('or', NUMBER, NUMBER): BaseType(BOOLEAN),
    ('then', NUMBER, NUMBER): BaseType(BOOLEAN),
    ('equal', NUMBER, NUMBER): BaseType(BOOLEAN),
    ('nEqual', NUMBER, NUMBER): BaseType(BOOLEAN),
    ('greater', NUMBER, NUMBER): BaseType(BOOLEAN),
    ('less', NUMBER, NUMBER): BaseType(BOOLEAN),
    ('greaterEqual', NUMBER, NUMBER): BaseType(BOOLEAN),
    ('lessEqual', NUMBER, NUMBER): BaseType(BOOLEAN),

    ('union', SET, SET): SetType(BaseType(UNKNOW)),
    ('inter', SET, SET): SetType(BaseType(UNKNOW)),
    ('symDiff', SET, SET): SetType(BaseType(UNKNOW)),
    ('cross', SET, SET): SetType(TupleType([BaseType(UNKNOW)])),
    ('sub', SET, SET): SetType(BaseType(UNKNOW)),
    ('pow', SET, NUMBER): SetType(BaseType(UNKNOW)),

    ('in', SET, SET): BaseType(BOOLEAN),
    ('in', NUMBER, SET): BaseType(BOOLEAN),
    ('in', TEXT, SET): BaseType(BOOLEAN),
    ('in', REFERENCE, SET): BaseType(BOOLEAN),
    ('in', FUNCTION, SET): BaseType(BOOLEAN),
    ('in', BOOLEAN, SET): BaseType(BOOLEAN),
    ('in', TUPLE, SET): BaseType(BOOLEAN),
    ('in', INFINITE, SET): BaseType(BOOLEAN),
    ('in', INDETERMINATE, SET): BaseType(BOOLEAN),
    ('in', NULL, SET): BaseType(BOOLEAN),
    ('in', EXPRESION, SET): BaseType(BOOLEAN),
    ('in', OBJECT, SET): BaseType(BOOLEAN),
    ('in', UNKNOW, SET): BaseType(BOOLEAN),
    ('subset', SET, SET): BaseType(BOOLEAN),

    ('notin', SET, SET): BaseType(BOOLEAN),
    ('notin', NUMBER, SET): BaseType(BOOLEAN),
    ('notin', TEXT, SET): BaseType(BOOLEAN),
    ('notin', REFERENCE, SET): BaseType(BOOLEAN),
    ('notin', FUNCTION, SET): BaseType(BOOLEAN),
    ('notin', BOOLEAN, SET): BaseType(BOOLEAN),
    ('notin', TUPLE, SET): BaseType(BOOLEAN),
    ('notin', INFINITE, SET): BaseType(BOOLEAN),
    ('notin', INDETERMINATE, SET): BaseType(BOOLEAN),
    ('notin', NULL, SET): BaseType(BOOLEAN),
    ('notin', EXPRESION, SET): BaseType(BOOLEAN),
    ('notin', OBJECT, SET): BaseType(BOOLEAN),

    ('del', SET, SET): BaseType(BOOLEAN),
    ('del', SET, NUMBER): BaseType(BOOLEAN),
    ('del', SET, TEXT): BaseType(BOOLEAN),
    ('del', SET, REFERENCE): BaseType(BOOLEAN),
    ('del', SET, FUNCTION): BaseType(BOOLEAN),
    ('del', SET, BOOLEAN): BaseType(BOOLEAN),
    ('del', SET, TUPLE): BaseType(BOOLEAN),
    ('del', SET, INFINITE): BaseType(BOOLEAN),
    ('del', SET, INDETERMINATE): BaseType(BOOLEAN),
    ('del', SET, NULL): BaseType(BOOLEAN),
    ('del', SET, EXPRESION): BaseType(BOOLEAN),
    ('del', SET, OBJECT): BaseType(BOOLEAN),

    ('add', TEXT, TEXT): BaseType(TEXT),
    ('add', TEXT, NUMBER): BaseType(TEXT),
    ('add', NUMBER, TEXT): BaseType(TEXT),
    ('mul', TEXT, NUMBER): BaseType(TEXT),

    ('add', EXPRESION, NUMBER): BaseType(EXPRESION),
    ('add', EXPRESION, TEXT): BaseType(EXPRESION),
    ('add', EXPRESION, INFINITE): BaseType(EXPRESION),
    ('add', NUMBER, EXPRESION): BaseType(EXPRESION),
    ('add', TEXT, EXPRESION): BaseType(EXPRESION),
    ('add', INFINITE, EXPRESION): BaseType(EXPRESION),

    ('and', BOOLEAN, BOOLEAN): BaseType(BOOLEAN),
    ('or', BOOLEAN, BOOLEAN): BaseType(BOOLEAN),
    ('then', BOOLEAN, BOOLEAN): BaseType(BOOLEAN),
    ('equal', BOOLEAN, BOOLEAN): BaseType(BOOLEAN),
    ('nEqual', BOOLEAN, BOOLEAN): BaseType(BOOLEAN),

    ('pow', NUMBER, INFINITE): UnionType({BaseType(NUMBER), BaseType(INDETERMINATE)})
}

for _operation in ("add", "sub", "mul", "div", "mod", "pow"):
    for _left_type in (NUMBER, EXPRESION):
        for _right_type in (NUMBER, EXPRESION):
            if EXPRESION in (_left_type, _right_type):
                TYPE_BINARY_MATRIX[(_operation, _left_type, _right_type)] = BaseType(EXPRESION)

for _operation in ("equal", "nEqual", "greater", "less", "greaterEqual", "lessEqual"):
    for _left_type in (NUMBER, EXPRESION):
        for _right_type in (NUMBER, EXPRESION):
            if EXPRESION in (_left_type, _right_type):
                TYPE_BINARY_MATRIX[(_operation, _left_type, _right_type)] = BaseType(ABOOL)

for _operation in ("and", "or", "then"):
    TYPE_BINARY_MATRIX[(_operation, ABOOL, ABOOL)] = BaseType(ABOOL)
    TYPE_BINARY_MATRIX[(_operation, ABOOL, BOOLEAN)] = BaseType(ABOOL)
    TYPE_BINARY_MATRIX[(_operation, BOOLEAN, ABOOL)] = BaseType(ABOOL)

for _operation in ("union", "inter", "symDiff"):
    TYPE_BINARY_MATRIX[(_operation, ABSTRACT_SET, ABSTRACT_SET)] = BaseType(ABSTRACT_SET)
TYPE_BINARY_MATRIX[("sub", ABSTRACT_SET, ABSTRACT_SET)] = BaseType(ABOOL)
for _left_type in (SET, ABSTRACT_SET):
    for _right_type in (SET, ABSTRACT_SET):
        if ABSTRACT_SET in (_left_type, _right_type):
            TYPE_BINARY_MATRIX[("subset", _left_type, _right_type)] = BaseType(ABOOL)

for _operation in ("in", "notin"):
    for _element_type in (
        SET, LIST, NUMBER, TEXT, REFERENCE, FUNCTION, BOOLEAN, ABOOL, TUPLE,
        INFINITE, INDETERMINATE, NULL, EXPRESION, OBJECT, UNKNOW, ABSTRACT_SET,
    ):
        TYPE_BINARY_MATRIX[(_operation, _element_type, ABSTRACT_SET)] = BaseType(ABOOL)
        TYPE_BINARY_MATRIX[(_operation, _element_type, SET)] = BaseType(BOOLEAN)
        TYPE_BINARY_MATRIX[(_operation, _element_type, LIST)] = BaseType(BOOLEAN)
        TYPE_BINARY_MATRIX[(_operation, _element_type, TUPLE)] = BaseType(BOOLEAN)

TYPE_UNARY_MATRIX = {
    ('not', NUMBER): BaseType(BOOLEAN),
    ('pos', NUMBER): BaseType(NUMBER),
    ('neg', NUMBER): BaseType(NUMBER),
    ('fact', NUMBER): BaseType(NUMBER),
    ('sqrt', NUMBER): BaseType(NUMBER),
    ('pos', EXPRESION): BaseType(EXPRESION),
    ('neg', EXPRESION): BaseType(EXPRESION),
    ('sqrt', EXPRESION): BaseType(EXPRESION),
    ('not', ABOOL): BaseType(ABOOL),
}

def _get_single_type(node: dict) -> HezaType:
    if not node or 'type' not in node:
        return BaseType(UNKNOW)
    
    t = node['type']
    if t == 'number': return LiteralType(BaseType(NUMBER), node.get('value', 0))
    elif t == 'bool': return LiteralType(BaseType(BOOLEAN), node.get('value', True))
    elif t == 'expresion': return LiteralType(BaseType(EXPRESION), f"'{node.get('value', "")}'")
    elif t == 'text': return LiteralType(BaseType(TEXT), f'"{node.get('value', '')}"')
    elif t == 'null': return BaseType(NULL)
    elif t == 'indeterminate': return BaseType(INDETERMINATE)
    elif t == 'infinite': return BaseType(INFINITE)
    elif t == 'ARROBA': return BaseType(NUMBER)
    elif t == 'abs': return BaseType(NUMBER)
    elif t == 'foreach': return BaseType(BOOLEAN)
    elif t == 'exist': return BaseType(BOOLEAN)
    elif t == 'definiteIntegral': return BaseType(EXPRESION)
    elif t == 'indefiniteIntegral': return BaseType(EXPRESION)
    elif t == 'derivative': return BaseType(EXPRESION)
    elif t == 'lim': return BaseType(EXPRESION)
    elif t == 'totalEval': return BaseType(EXPRESION)
    elif t == 'eval': return BaseType(EXPRESION)
    elif t == 'object_instantiation': return ObjectType(node.get('object_name', 'Objecto Anonimo'))
    elif t == 'range': return SetType(BaseType(NUMBER))
    elif t == 'inferred':
        inferred_type = node.get('value')
        return inferred_type if isinstance(inferred_type, HezaType) else BaseType(UNKNOW)
    elif t == 'abstract':
        definition = node.get('definition')
        if definition == 'Scalar': return BaseType(EXPRESION)
        if definition == 'Bool': return BaseType(ABOOL)
        if definition == 'Set': return BaseType(ABSTRACT_SET)
        if definition == 'Tuple':
            return TupleType([BaseType(EXPRESION) for _ in node.get('params', [])])
    
    return BaseType(UNKNOW)

def _get_inner_tuple_type(node: list, scope: Scope) -> HezaType:

    tuple_types : list[HezaType] = []

    for val in node:

        tuple_types.append(inferences_type(val, scope))

    return TupleType(tuple_types)

def _get_inner_set_type(node: list, scope: Scope) -> HezaType:

    result_types : set[HezaType] = set()

    for val in node:
        val_type = inferences_type(val, scope=scope)

        if isinstance(val_type, UnionType):
            result_types = result_types | val_type.posible_types

        else:
            result_types = result_types | {val_type}

    if not result_types:
        return SetType(BaseType(UNKNOW))
    return SetType(UnionType(result_types) if len(result_types) != 1 else result_types.pop())


def _merge_types(types: list[HezaType]) -> HezaType:
    merged: set[HezaType] = set()
    for type_ in types:
        if isinstance(type_, UnionType):
            merged.update(type_.posible_types)
        else:
            merged.add(type_)
    if BaseType(UNKNOW) in merged:
        return BaseType(UNKNOW)
    if BaseType(ERROR) in merged:
        return BaseType(ERROR)
    if not merged:
        return BaseType(UNKNOW)
    return UnionType(merged) if len(merged) > 1 else next(iter(merged))


def _get_inner_list_type(node: list, scope: Scope) -> HezaType:
    return ListType(_merge_types([inferences_type(value, scope) for value in node]))


def _apply_binary_type(operation: str, left: HezaType, right: HezaType) -> HezaType:
    results = []
    for left_type in left:
        for right_type in right:
            left_name = left_type.__repr__()
            right_name = right_type.__repr__()
            if left_name == UNKNOW or right_name == UNKNOW:
                results.append(BaseType(UNKNOW))
            elif left_name == ERROR or right_name == ERROR:
                results.append(BaseType(ERROR))
            else:
                results.append(TYPE_BINARY_MATRIX.get(
                    (operation, left_name, right_name),
                    BaseType(ERROR),
                ))
    return _merge_types(results)


def _get_matrix_dimensions(value: TupleType) -> tuple[int, int] | None:
    if not value.inner_type or not all(isinstance(row, TupleType) for row in value.inner_type):
        return None
    columns = len(value.inner_type[0].inner_type)
    if any(len(row.inner_type) != columns for row in value.inner_type):
        return None
    return len(value.inner_type), columns


def _get_arithmetic_result_type(type_names: list[str]) -> HezaType:
    if not type_names:
        return BaseType(UNKNOW)
    if ERROR in type_names:
        return BaseType(ERROR)
    if UNKNOW in type_names:
        return BaseType(UNKNOW)
    if any(type_name not in (NUMBER, EXPRESION) for type_name in type_names):
        return BaseType(ERROR)
    return BaseType(EXPRESION if EXPRESION in type_names else NUMBER)


def _get_vector_norm_type(value: HezaType) -> HezaType:
    if isinstance(value, BaseType) and value.type_name == UNKNOW:
        return BaseType(UNKNOW)
    if not isinstance(value, TupleType):
        return BaseType(ERROR)
    if _get_matrix_dimensions(value) is not None or any(
        isinstance(component, TupleType) for component in value.inner_type
    ):
        return BaseType(ERROR)
    component_types = [
        possible.__repr__()
        for component in value.inner_type
        for possible in component
    ]
    return _get_arithmetic_result_type(component_types or [NUMBER])


def _get_determinant_type(value: HezaType) -> HezaType:
    if isinstance(value, BaseType) and value.type_name == UNKNOW:
        return BaseType(UNKNOW)
    if not isinstance(value, TupleType):
        return BaseType(ERROR)
    dimensions = _get_matrix_dimensions(value)
    if dimensions is None or dimensions[0] != dimensions[1]:
        return BaseType(ERROR)
    component_types = [
        possible.__repr__()
        for row in value.inner_type
        for component in row.inner_type
        for possible in component
    ]
    return _get_arithmetic_result_type(component_types)


def _get_dot_product_type(left: list[HezaType], right: list[HezaType]) -> HezaType:
    if len(left) != len(right) or not left:
        return BaseType(ERROR)
    products = [
        _apply_binary_type("mul", left_value, right_value)
        for left_value, right_value in zip(left, right)
    ]
    result = products[0]
    for product in products[1:]:
        result = _apply_binary_type("add", result, product)
    return result


def _get_tuple_binary_type(operation: str, left: HezaType, right: HezaType) -> HezaType:
    if operation in ("add", "sub") and (
        isinstance(left, TupleType) or isinstance(right, TupleType)
    ):
        if not isinstance(left, TupleType) or not isinstance(right, TupleType):
            return BaseType(ERROR)
        if len(left.inner_type) != len(right.inner_type):
            return BaseType(ERROR)
        components = [
            _get_tuple_binary_type(operation, left_value, right_value)
            for left_value, right_value in zip(left.inner_type, right.inner_type)
        ]
        if any(
            isinstance(possible, BaseType) and possible.type_name == ERROR
            for component in components
            for possible in component
        ):
            return BaseType(ERROR)
        return TupleType(components)

    if operation == "mul" and (
        isinstance(left, TupleType) or isinstance(right, TupleType)
    ):
        if isinstance(left, TupleType) and isinstance(right, TupleType):
            return BaseType(ERROR)
        values, scalar = (left.inner_type, right) if isinstance(left, TupleType) else (right.inner_type, left)
        components = [
            _get_tuple_binary_type(operation, value, scalar)
            for value in values
        ]
        if any(
            isinstance(possible, BaseType) and possible.type_name == ERROR
            for component in components
            for possible in component
        ):
            return BaseType(ERROR)
        return TupleType(components)

    return _apply_binary_type(operation, left, right)


def _get_tuple_cross_type(left: TupleType, right: TupleType) -> HezaType:
    left_dimensions = _get_matrix_dimensions(left)
    right_dimensions = _get_matrix_dimensions(right)

    if left_dimensions is None and right_dimensions is None:
        if len(left.inner_type) != 3 or len(right.inner_type) != 3:
            return BaseType(ERROR)
        a, b = left.inner_type, right.inner_type
        return TupleType([
            _apply_binary_type("sub", _apply_binary_type("mul", a[1], b[2]), _apply_binary_type("mul", a[2], b[1])),
            _apply_binary_type("sub", _apply_binary_type("mul", a[2], b[0]), _apply_binary_type("mul", a[0], b[2])),
            _apply_binary_type("sub", _apply_binary_type("mul", a[0], b[1]), _apply_binary_type("mul", a[1], b[0])),
        ])

    if left_dimensions is not None and right_dimensions is not None:
        rows, shared = left_dimensions
        right_rows, columns = right_dimensions
        if shared != right_rows:
            return BaseType(ERROR)
        return TupleType([
            TupleType([
                _get_dot_product_type(
                    row.inner_type,
                    [right.inner_type[index].inner_type[column] for index in range(right_rows)],
                )
                for column in range(columns)
            ])
            for row in left.inner_type
        ])

    if left_dimensions is not None:
        if left_dimensions[1] != len(right.inner_type):
            return BaseType(ERROR)
        return TupleType([
            _get_dot_product_type(row.inner_type, right.inner_type)
            for row in left.inner_type
        ])

    if right_dimensions is not None:
        if len(left.inner_type) != right_dimensions[0]:
            return BaseType(ERROR)
        return TupleType([
            _get_dot_product_type(
                left.inner_type,
                [row.inner_type[column] for row in right.inner_type],
            )
            for column in range(right_dimensions[1])
        ])

    return BaseType(ERROR)


def _get_math_function_returns(math_funcion: dict, scope: Scope) -> HezaType:

    if not math_funcion or not math_funcion.get('expresions'):
        return BaseType(UNKNOW)

    exprs = math_funcion.get('expresions', [])

    result_types : set[HezaType] = set()

    for expr in exprs:

        result_node = expr.get('expresion')

        result_type = inferences_type(node=result_node, scope=scope)

        if isinstance(result_type, UnionType):
            result_types = result_types | result_type.posible_types
        else:
            result_types = result_types | {result_type}

    return UnionType(result_types) if len(result_types) != 1 else result_types.pop()

def _get_all_returns_type(body: list[dict], scope: Scope) -> HezaType:
    result_types : set[HezaType] = set()

    if body:

        for inst in body:
            if not isinstance(inst, dict):
                continue
                
            if inst.get('type') == 'return':
                values = inst.get('values', [])
                types = [inferences_type(node=value, scope=scope) for value in values]
                for t in types:

                    if isinstance(t, UnionType):
                        result_types = result_types | t.posible_types
                    else:
                        result_types = result_types | {t}

            elif 'body' in inst:

                inner_type = _get_all_returns_type(body=inst['body'], scope=scope)

                if isinstance(inner_type, UnionType):
                    result_types = result_types | inner_type.posible_types
                else:
                    result_types = result_types | {inner_type}

            elif inst.get('type') == 'conditional':

                for branch in inst.get('branches', []): 

                    branch_types = _get_all_returns_type(body=branch.get('body', []), scope=scope)

                    if isinstance(branch_types, UnionType):
                        result_types = result_types | branch_types.posible_types
                    else:
                        result_types = result_types | {branch_types}

                if 'else_body' in inst:

                    else_types = _get_all_returns_type(body=inst['else_body'], scope=scope)

                    if isinstance(else_types, UnionType):
                        result_types = result_types | else_types.posible_types
                    else:    
                        result_types = result_types | {else_types}

    return UnionType(result_types) if len(result_types) != 1 else result_types.pop()

def _get_collection_item_type(collection_type: HezaType) -> HezaType:
    item_types: set[HezaType] = set()
    for possible_type in collection_type:
        if isinstance(possible_type, (SetType, ListType)):
            item_types.update(possible_type.inner_type)
        elif isinstance(possible_type, TupleType):
            for item_type in possible_type.inner_type:
                item_types.update(item_type)
        elif possible_type == BaseType(UNKNOW):
            item_types.add(possible_type)
    if not item_types:
        return BaseType(UNKNOW)
    return UnionType(item_types) if len(item_types) > 1 else next(iter(item_types))


def _get_call_type(node: dict, scope: Scope, args: list[dict] | None = None) -> HezaType:
    node_type = node.get('type')

    if node_type == 'id':
        var_name = node['value']
        var_node = scope.buscar_simbolo(nombre=var_name)

        if not var_node or not var_node.get('type'):
            return BaseType(ERROR)
        
        if var_node['type'] != 'function':
            return BaseType(UNKNOW)
        
        func_node = var_node['value']

        if func_node.get('type') == 'builtin_function':
            return_type = func_node.get('return_type', UNKNOW)
            if return_type == 'determinant':
                return (
                    _get_determinant_type(inferences_type(args[0], scope))
                    if args else BaseType(ERROR)
                )
            if return_type == 'collection_item':
                if not args:
                    return BaseType(ERROR)
                return _get_collection_item_type(inferences_type(args[0], scope))
            if return_type == 'text_list':
                return ListType(BaseType(TEXT))
            if return_type == 'same_as_argument':
                return inferences_type(args[0], scope) if args else BaseType(UNKNOW)
            return BaseType(return_type)

        if func_node.get('type') == 'function':
            return _get_math_function_returns(math_funcion=func_node, scope=scope)

        body = func_node.get('body', [])

        root_scope = scope.obtener_root()
        func_scope = root_scope.buscar_scope(row=func_node.get('fila', 1), col=func_node.get('columna', 1))
        
        if not func_scope:
            func_scope = scope

        return _get_all_returns_type(body=body, scope=func_scope)

    else:
        return BaseType(UNKNOW)
            
def _get_attribute_access_type(node: dict, scope: Scope) -> HezaType:
    if not node or not isinstance(node, dict) or "object" not in node:
        return BaseType(UNKNOW)

    object_node = node['object']
    object_type = inferences_type(node=object_node, scope=scope)

    for t in object_type:

        if isinstance(t, ObjectType):
            object_name = t.object_name

            obj_decl_node = scope.buscar_objeto_definicion(object_name)

            if obj_decl_node and isinstance(obj_decl_node, dict):
                attribute_name = node.get('attribute')
                atributos = obj_decl_node.get('attributes', {})

                if attribute_name not in atributos.keys():
                    continue

                for attr, node_attr in atributos.items():
                    if attr == attribute_name:
                        val_node = node_attr.get('value', {}) if isinstance(node_attr, dict) and 'value' in node_attr else node_attr
                        possible_type = inferences_type(node=val_node, scope=scope)
                        return UnionType({possible_type, BaseType(UNKNOW)})

    return BaseType(UNKNOW)

def _get_cross_product_type(node: dict, scope: Scope) -> HezaType:

    leftType = inferences_type(node=node['leftValue'], scope=scope)
    rightType = inferences_type(node=node['rightValue'], scope=scope)

    if (isinstance(leftType, BaseType) and leftType.type_name == UNKNOW) \
        or (isinstance(rightType, BaseType) and rightType.type_name == UNKNOW): return BaseType(UNKNOW)

    if not isinstance(leftType, SetType) or not isinstance(rightType, SetType): return BaseType(ERROR)

    result_type : list[HezaType] = []

    inner_left_type = leftType.inner_type
    inner_right_type = rightType.inner_type

    if isinstance(inner_left_type, TupleType):
        result_type += inner_left_type.inner_type
    else:
        result_type += [inner_left_type]

    if isinstance(inner_right_type, TupleType):
        result_type += inner_right_type.inner_type
    else:
        result_type += [inner_right_type]

    return SetType(TupleType(result_type))

def _get_set_at_pow_number_type(node: dict, scope: Scope) -> HezaType:

    posibles_sets : set[HezaType] = set()

    leftType = inferences_type(node=node['leftValue'], scope=scope)
    rightType = inferences_type(node=node['rightValue'], scope=scope)


    if isinstance(leftType, SetType) and isinstance(rightType, LiteralType) and rightType.base_type.type_name == NUMBER:
        base_type : list[HezaType] = []

        if isinstance(leftType.inner_type, TupleType):
            base_type = leftType.inner_type.inner_type
        else:
            base_type = [leftType.inner_type]

        for lit in rightType.literals:

            if not isinstance(lit, int):
                posibles_sets.add(BaseType(ERROR))

            else:
                posibles_sets.add(SetType(TupleType(base_type * lit)))

    else:
        return BaseType(UNKNOW)

    return UnionType(posibles_sets)

TYPE_CACHE = {}

def inferences_type(node: dict, scope: Scope) -> HezaType:
    if not node or not isinstance(node, dict) or not node.get('type'):
        return BaseType(UNKNOW)

    node_id = id(node)

    if node_id in TYPE_CACHE:
        if TYPE_CACHE[node_id] == {"COMPUTING"}:
            return BaseType(UNKNOW)
        return TYPE_CACHE[node_id]

    if node['type'] == "binaryOperation" and node.get('operation') in BINARY_OPERATIONS:

        if node['operation'] in ('cross', 'dot'):
            left = inferences_type(node=node['leftValue'], scope=scope)
            right = inferences_type(node=node['rightValue'], scope=scope)
            if node['operation'] == 'cross':
                if isinstance(left, SetType) and isinstance(right, SetType):
                    return _get_cross_product_type(node=node, scope=scope)
                if isinstance(left, TupleType) and isinstance(right, TupleType):
                    return _get_tuple_cross_type(left, right)
                return BaseType(UNKNOW) if BaseType(UNKNOW) in (left, right) else BaseType(ERROR)
            if not isinstance(left, TupleType) or not isinstance(right, TupleType):
                return BaseType(UNKNOW) if BaseType(UNKNOW) in (left, right) else BaseType(ERROR)
            if _get_matrix_dimensions(left) is not None or _get_matrix_dimensions(right) is not None:
                return BaseType(ERROR)
            return _get_dot_product_type(left.inner_type, right.inner_type)

        left = inferences_type(node=node['leftValue'], scope=scope)
        right = inferences_type(node=node['rightValue'], scope=scope)

        if node['operation'] == 'pow' and isinstance(left, SetType) \
            and isinstance(right, LiteralType) and right.base_type.type_name == NUMBER:
            return _get_set_at_pow_number_type(node=node, scope=scope)

        result_types : set[HezaType] = set()

        for leftType in left:
            for rightType in right:
                if node['operation'] in ('add', 'sub') and isinstance(leftType, TupleType) and isinstance(rightType, TupleType):
                    result_types.add(_get_tuple_binary_type(node['operation'], leftType, rightType))
                    continue
                if node['operation'] == 'mul' and isinstance(leftType, TupleType):
                    result_types.add(_get_tuple_binary_type('mul', leftType, rightType))
                    continue
                if node['operation'] == 'mul' and isinstance(rightType, TupleType):
                    result_types.add(_get_tuple_binary_type('mul', leftType, rightType))
                    continue
                if node['operation'] == 'add' and isinstance(leftType, ListType) and isinstance(rightType, ListType):
                    result_types.add(ListType(_merge_types([leftType.inner_type, rightType.inner_type])))
                    continue
                if node['operation'] == 'mul' and isinstance(leftType, ListType) and rightType.__repr__() == NUMBER:
                    result_types.add(leftType)
                    continue
                if node['operation'] == 'mul' and isinstance(rightType, ListType) and leftType.__repr__() == NUMBER:
                    result_types.add(rightType)
                    continue

                leftType = leftType.__repr__()
                rightType = rightType.__repr__()

                if leftType == UNKNOW or rightType == UNKNOW:
                    result_types.add(BaseType(UNKNOW))
                elif leftType == ERROR or rightType == ERROR:
                    result_types.add(BaseType(ERROR))
                else:
                    key = (node['operation'], leftType, rightType)
                    result_types.add(TYPE_BINARY_MATRIX.get(key, BaseType(ERROR)))

        return UnionType(result_types) if len(result_types) != 1 else result_types.pop()
    
    elif node['type'] == "unaryOperation" and node['operation'] in UNARY_OPERATIONS:
        values = inferences_type(node=node['value'], scope=scope)

        result_types : set[HezaType] = set()

        for value in values:

            value = value.__repr__()
            
            if value == UNKNOW:
                result_types.add(BaseType(UNKNOW))
            elif value == ERROR:
                result_types.add(BaseType(UNKNOW))
            else:
                key = (node['operation'], value)
                result_types.add(TYPE_UNARY_MATRIX.get(key, BaseType(ERROR)))

        return UnionType(result_types) if len(result_types) != 1 else result_types.pop()
    
    elif node['type'] == 'id':
        var_name = node['value']
        symbol = scope.buscar_simbolo(nombre=var_name)

        if not symbol:
            from scope import resolve_superfunction
            super_match = resolve_superfunction(var_name)
            if super_match:
                base_name, _, super_info = super_match
                if scope.buscar_simbolo(nombre=base_name):
                    return BaseType(super_info.get("type", UNKNOW))
            return BaseType(UNKNOW)
        
        if symbol.get('type') == 'object':
            return ObjectType(var_name)
        elif symbol.get('type') == 'function':
            return BaseType(FUNCTION)
        
        symbol_value_dict = symbol.get('value')
        if isinstance(symbol_value_dict, dict) and 'value' in symbol_value_dict:
            TYPE_CACHE[node_id] = {"COMPUTING"}
            resolved_types = inferences_type(node=symbol_value_dict['value'], scope=scope)
            TYPE_CACHE[node_id] = resolved_types
            return resolved_types
        else:
            return BaseType(UNKNOW)

    elif node['type'] == 'access':
        set_type = inferences_type(node=node.get('set', {}), scope=scope)
        index_type = inferences_type(node=node.get('index', {}), scope=scope)

        result_types : set[HezaType] = set()

        for t in set_type:

            if t == BaseType(ERROR):
                result_types.add(BaseType(ERROR))

            elif t == BaseType(UNKNOW):
                result_types.add(BaseType(UNKNOW))

            elif isinstance(t, TupleType):

                if isinstance(index_type, LiteralType) and index_type.base_type.type_name == NUMBER:
                    for lit in [lit for lit in index_type.literals]:
                        if lit < 0 or lit >= len(t.inner_type):
                            result_types.add(BaseType(ERROR))
                        else:
                            result_types.add(t.inner_type[int(lit)])
                else:
                    result_types = result_types | set(t.inner_type)

            elif isinstance(t, ListType):
                result_types.update(t.inner_type)

            elif t == BaseType(TEXT):
                result_types.add(BaseType(TEXT))

            else:
                return BaseType(ERROR)

        return UnionType(result_types) if result_types else BaseType(UNKNOW)

    elif node['type'] == 'call':
        return _get_call_type(
            node=node.get('callee', {}),
            scope=scope,
            args=node.get('args', []),
        )

    elif node['type'] == 'attribute_access': return _get_attribute_access_type(node=node, scope=scope)

    elif node['type'] in ('summation', 'production'): return inferences_type(node=node.get('expresion', {}), scope=scope)

    elif node['type'] == 'ternaryOperation':

        trueValue = node.get('trueValue', {})
        falseValue = node.get('falseValue', {})

        trueValueTypes = inferences_type(node=trueValue, scope=scope)
        falseValueTypes = inferences_type(node=falseValue, scope=scope)

        return UnionType({trueValueTypes, falseValueTypes})


    elif node['type'] == 'convertion':

        toType = node.get('toType', {})

        if toType.get('type') == 'id':
            target_name = toType.get('value')

            mapping = {
                "Number": NUMBER,
                "Text": TEXT,
                "Set": SET,
                "Bool": BOOLEAN,
                "Inf": INFINITE,
                "Null": NULL,
                "Nah": INDETERMINATE,
                "Expresion": EXPRESION
            }
            
            if target_name in mapping:
                return BaseType(mapping[target_name])

        return inferences_type(node=toType, scope=scope)
    
    elif node['type'] == 'reference': return RefType(inferences_type(node=node.get('expresion', {}), scope=scope))
    
    elif node['type'] == 'object_declaration': return ObjectType(node.get('name', 'anonimo'))

    elif node['type'] in ('fun', 'function'): return BaseType(FUNCTION)

    elif node['type'] == 'set': return _get_inner_set_type(node=node.get('value', []), scope=scope)
    elif node['type'] == 'list': return _get_inner_list_type(node=node.get('values', []), scope=scope)
    elif node['type'] == 'tuple': return _get_inner_tuple_type(node=node.get('values', []), scope=scope)
    elif node['type'] == 'norm':
        return _get_vector_norm_type(inferences_type(node.get('value', {}), scope))
    elif node['type'] == 'nabla':
        variables = node.get('variables', {}).get('values', [])
        if not variables or any(variable.get('type') != 'id' for variable in variables):
            return BaseType(ERROR)
        expression_type = inferences_type(node.get('expression', {}), scope)
        if isinstance(expression_type, TupleType):
            if len(expression_type.inner_type) != len(variables):
                return BaseType(ERROR)
            component_types = [
                possible.__repr__()
                for component in expression_type.inner_type
                for possible in component
            ]
            if not component_types or any(
                type_name not in (NUMBER, EXPRESION, UNKNOW)
                for type_name in component_types
            ):
                return BaseType(ERROR)
            if any(type_name in (EXPRESION, UNKNOW) for type_name in component_types):
                return BaseType(EXPRESION)
            return BaseType(NUMBER)
        scalar_types = [possible.__repr__() for possible in expression_type]
        if scalar_types and all(
            type_name in (NUMBER, EXPRESION, UNKNOW)
            for type_name in scalar_types
        ):
            derivative_type = (
                BaseType(EXPRESION)
                if any(type_name in (EXPRESION, UNKNOW) for type_name in scalar_types)
                else BaseType(NUMBER)
            )
            return TupleType([derivative_type for _ in variables])
        return BaseType(ERROR)

    elif node['type'] == 'filter': return inferences_type(node=node.get('set', {}), scope=scope)
    elif node['type'] == 'transformation': return SetType(inferences_type(node=node.get("expresion", {}), scope=scope))

    else: return _get_single_type(node=node)

    return BaseType(UNKNOW)