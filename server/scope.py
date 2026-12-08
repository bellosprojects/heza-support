def _builtin_function(
    params: list[str], docstring: str, return_type: str
) -> dict[str, object]:
    return {
        "type": "builtin_function",
        "params": params,
        "docstring": docstring,
        "return_type": return_type,
    }


FUNCIONES_NATIVAS: dict[str, dict[str, object]] = {
    "max": _builtin_function(["values"], "Máximo de un conjunto, lista o tupla.", "collection_item"),
    "min": _builtin_function(["values"], "Mínimo de un conjunto, lista o tupla.", "collection_item"),
    "det": _builtin_function(["matrix"], "Determinante de una matriz cuadrada.", "determinant"),
    "rand": _builtin_function(["min", "max"], "Entero aleatorio entre min y max, inclusive.", "number"),
    "random": _builtin_function([], "Número aleatorio entre 0 y 1.", "number"),
    "ln": _builtin_function(["x"], "Logaritmo natural.", "number"),
    "exp": _builtin_function(["x"], "Exponencial.", "number"),
    "sqrt": _builtin_function(["x"], "Raíz cuadrada.", "number"),
    "floor": _builtin_function(["x"], "Redondea hacia abajo.", "number"),
    "ceil": _builtin_function(["x"], "Redondea hacia arriba.", "number"),
    "abs": _builtin_function(["x"], "Valor absoluto.", "number"),
    "round": _builtin_function(["x", "digits"], "Redondea a una cantidad de decimales; digits es opcional.", "number"),
    "trunc": _builtin_function(["x"], "Trunca la parte decimal.", "number"),
    "sign": _builtin_function(["x"], "Devuelve -1, 0 o 1 según el signo.", "number"),
    "log": _builtin_function(["x", "base"], "Logaritmo de x en la base indicada.", "number"),
    "degrees": _builtin_function(["x"], "Convierte radianes a grados.", "number"),
    "radians": _builtin_function(["x"], "Convierte grados a radianes.", "number"),
    "hypot": _builtin_function(["x", "y"], "Hipotenusa de un triángulo rectángulo.", "number"),
    "factorial": _builtin_function(["x"], "Factorial de un entero no negativo.", "number"),
    "gcd": _builtin_function(["x", "y"], "Máximo común divisor.", "number"),
    "lcm": _builtin_function(["x", "y"], "Mínimo común múltiplo.", "number"),
    "is_even": _builtin_function(["x"], "Indica si un entero es par.", "bool"),
    "is_odd": _builtin_function(["x"], "Indica si un entero es impar.", "bool"),
    "length": _builtin_function(["value"], "Longitud de texto o colección.", "number"),
    "char_at": _builtin_function(["value", "index"], "Carácter de un texto en la posición indicada.", "text"),
    "substring": _builtin_function(["value", "start", "end"], "Extrae un segmento de texto.", "text"),
    "contains": _builtin_function(["value", "search"], "Indica si un texto contiene otro.", "bool"),
    "starts_with": _builtin_function(["value", "prefix"], "Indica si un texto empieza con un prefijo.", "bool"),
    "ends_with": _builtin_function(["value", "suffix"], "Indica si un texto termina con un sufijo.", "bool"),
    "upper": _builtin_function(["value"], "Convierte el texto a mayúsculas.", "text"),
    "lower": _builtin_function(["value"], "Convierte el texto a minúsculas.", "text"),
    "trim": _builtin_function(["value"], "Elimina espacios al inicio y al final.", "text"),
    "replace": _builtin_function(["value", "old", "new"], "Reemplaza ocurrencias de un texto.", "text"),
    "split": _builtin_function(["value", "separator"], "Divide un texto y devuelve una lista de textos.", "text_list"),
    "join": _builtin_function(["separator", "values"], "Une textos de una colección.", "text"),
    "choice": _builtin_function(["values"], "Elige un elemento aleatorio de una colección.", "collection_item"),
    "simplify": _builtin_function(["expression"], "Simplifica una expresión simbólica.", "same_as_argument"),
    "pressed": _builtin_function(["key"], "Indica si la tecla está presionada.", "bool"),
    "sleep": _builtin_function(["ms"], "Pausa el programa y devuelve null.", "null"),
    "lim": _builtin_function(["expr", "var -> value"], "Evalúa un límite.", "expresion"),
    "d": _builtin_function(["expr"], "Evalúa la derivada simbólica.", "expresion"),
    "eval": _builtin_function(["expr", "var = value"], "Evalúa una expresión sustituyendo una variable.", "expresion"),
}

for _name in (
    "sin", "cos", "tan", "cot", "sec", "csc",
    "arcsin", "arccos", "arctan", "arccot", "arcsec", "arccsc",
    "sinh", "cosh", "tanh", "coth", "sech", "csch",
    "arcsinh", "arccosh", "arctanh", "arccoth", "arcsech", "arccsch",
):
    FUNCIONES_NATIVAS[_name] = _builtin_function(
        ["theta"], f"Función trigonométrica o hiperbólica {_name}.", "number"
    )

TIPOS_NATIVOS = {
    'Text': {"type": "builtin_type", "docstring": "Cadena de caracteres nativa."},
    'Number': {"type": "builtin_type", "docstring": "Representación de valores numéricos de alta precisión."},
    'Set': {"type": "builtin_type", "docstring": "Conjunto matemático de elementos únicos."},
    'Bool': {"type": "builtin_type", "docstring": "Variable de dos estados"},
    'Inf': {"type": "builtin_type", "docstring": "Definicion de infinito"},
    'Null': {"type": "builtin_type", "docstring": "Valor nulo"},
    'Nah': {"type": "builtin_type", "docstring": "Indeterminacion (o no existe)"},
    'Expresion': {"type": "builtin_type", "docstring": "Expresion simbolica mutable"}
}

CONSTANTES_NATIVAS = {
    "pi": {
        "value": {"type": "number", "value": 3.141592653589793},
        "docstring": "Constante matemática π (3.141592653589793).",
    },
    "𝜋": {
        "value": {"type": "number", "value": 3.141592653589793},
        "docstring": "Constante matemática π (3.141592653589793).",
    },
}

from types_models import ObjectType

class Scope:

    def __init__(self, parent : Scope | None = None, start_row : int | float  = 0, start_col : int | float = 0, end_row : int |float = 0, end_col : int | float = 0):
        self.parent = parent
        self.start_row = start_row
        self.start_col = start_col
        self.end_row = end_row
        self.end_col = end_col

        self.funciones = {}
        self.objetos = {}
        self.variables = {}

        self.children : list[Scope] = []

    def contiene_posicion(self, row: int, col: int) -> bool:

        if row < self.start_row or row > self.end_row:
            return False
        
        if row == self.start_row and col < self.start_col:
            return False
        
        if row == self.end_row and col > self.end_col:
            return False
        
        return True
    
    def add_variable(self, nombre: str, variable) -> None:

        if nombre in self.obtener_simbolos_visibles()['variables'].keys():
            return

        self.variables[nombre] = variable

    def add_funcion(self, nombre: str, funcion):
        
        self.funciones[nombre] = funcion

    def add_object(self, nombre: str, objeto):

        self.objetos[nombre] = objeto

    def buscar_simbolo(self, nombre: str):

        if nombre in self.variables:
            return {
                "type": "variable",
                "value": self.variables[nombre]
            }
        
        if nombre in self.funciones:
            return {
                "type": "function",
                "value": self.funciones[nombre]
            }
        
        if nombre in self.objetos:
            return {
                "type": "object",
                "value": self.objetos[nombre]
            }
        
        if self.parent:

            return self.parent.buscar_simbolo(nombre)
        
        return None
    
    def buscar_scope(self, row: int, col: int):

        for child in self.children:
            scope_encontrado = child.buscar_scope(row, col)
            if scope_encontrado:
                return scope_encontrado
            
        if self.contiene_posicion(row, col):
            return self
        
        return None
    
    def obtener_simbolos_visibles(self):
        simbolos = {
            "variables": self.variables.copy(),
            "funciones": self.funciones.copy(),
            "objetos": self.objetos.copy()
        }

        if self.parent:
            simbolos_padre = self.parent.obtener_simbolos_visibles()
            
            # Fusionamos, dándole prioridad a lo local sobre lo del padre
            for k, v in simbolos_padre["variables"].items():
                if k not in simbolos["variables"]: simbolos["variables"][k] = v
                
            for k, v in simbolos_padre["funciones"].items():
                if k not in simbolos["funciones"]: simbolos["funciones"][k] = v
                
            for k, v in simbolos_padre["objetos"].items():
                if k not in simbolos["objetos"]: simbolos["objetos"][k] = v

        return simbolos
    
    def obtener_simbolos_locales(self):
        simbolos = {
            "variables": self.variables.copy(),
            "funciones": self.funciones.copy(),
            "objetos": self.objetos.copy()
        }

        return simbolos
    
    def obtener_instancias(self):
        from types_inference import inferences_type

        instancias = {}

        for var_name, var_data in self.obtener_simbolos_visibles()['variables'].items():
            if not var_data or not isinstance(var_data, dict) or 'value' not in var_data:
                continue
            
            val_node = var_data['value']
            if not val_node:
                continue

            tipos_inferidos = inferences_type(node=val_node, scope=self)

            for t in tipos_inferidos:
                if isinstance(t, ObjectType):
                    instancias[var_name] = t.object_name
                    break

        return instancias
    
    def buscar_objeto_definicion(self, nombre_objeto: str) -> dict | None:
        simbolos = self.obtener_simbolos_visibles()
        declared_objects = simbolos.get('objetos', {})

        # 1. Buscar en la raíz de los objetos visibles
        if nombre_objeto in declared_objects:
            obj = declared_objects[nombre_objeto]
            if isinstance(obj, dict) and 'value' in obj:
                return obj['value']
            return obj

        # 2. Buscar dentro de los atributos de módulos/pseudo-objetos
        for obj_name, obj_data in declared_objects.items():
            atributos = obj_data.get('attributes', {})
            if nombre_objeto in atributos:
                attr_node = atributos[nombre_objeto]
                if isinstance(attr_node, dict) and 'value' in attr_node:
                    return attr_node['value']
                return attr_node

        return None
    
    def obtener_root(self):

        if not self.parent:
            return self
        
        return self.parent.obtener_root()
    
from lexer import Lexer
from parser import Parser

def get_symbols_from_use(module_name: str) -> dict:
    try:
        clean_name = module_name
        if clean_name.startswith("./"):
            clean_name = clean_name[2:]
        file_path = clean_name + ".hz"

        file_ = open(file_path, "r", encoding="UTF-8")
        code = file_.read()

        tokens = Lexer(code=code).tokenize()
        ast, _, _ = Parser(tokens=tokens).parse_program()

        import os
        from pathlib import Path
        module_uri = Path(os.path.abspath(file_path)).as_uri()

        symbols : dict = {}

        for inst in ast.get('program', []):
            tipo = inst.get('type')

            inst['uri'] = module_uri

            if tipo == 'object_declaration':
                symbols[inst.get('name', 'anonimo')] = {
                    'value': inst,
                    'uri': module_uri
                }
            elif tipo in ('fun', 'function'):
                symbols[inst.get('name', 'anonima')] = {
                    'value': inst,
                    'uri': module_uri
                }
            elif tipo == 'asignacion':
                # También extraemos las variables globales que declare el módulo
                vars_ = [lvalue for lvalue in inst.get('lvalues', []) if lvalue.get("type", None) == "id"]
                value = inst.get("value", None) if len(vars_) == 1 else None
                for var in vars_:
                    var_name = var.get("value")
                    if var_name:
                        symbols[var_name] = {
                            'value': value,
                            'uri': module_uri
                        }
        return symbols
    except Exception as _:
        return {}

import math

def generate_scope_from_ast(ast: list, mini_scopes: list = [], document_uri: str = "") -> Scope:
    from types_inference import _get_collection_item_type, _merge_types, inferences_type
    from types_models import BaseType, TupleType
    from types_inference import UNKNOW

    global_scope = Scope(None, 1, 1, math.inf, math.inf)

    for func_name, func in FUNCIONES_NATIVAS.items():
        global_scope.funciones[func_name] = func

    for tipo_name, tipo in TIPOS_NATIVOS.items():
        global_scope.objetos[tipo_name] = tipo

    for const_name, const_data in CONSTANTES_NATIVAS.items():
        global_scope.variables[const_name] = const_data

    def _procesar_nodo(node: dict, scope_actual: Scope):
        if not isinstance(node, dict) or 'type' not in node:
            return

        if document_uri and 'uri' not in node:
            node['uri'] = document_uri
        
        tipo = node['type']

        if tipo in ['fun', 'function']:

            scope_actual.add_funcion(node.get('name', 'anonima'), node)

            nuevo_scope = Scope(
                parent=scope_actual,
                start_row=node.get('fila', 1),
                start_col=node.get('columna', 1),
                end_row=node.get('fila_end', 1),
                end_col=node.get('columna_end', 1)
            )

            parametros = node.get('params', node.get('args', []))

            for param in parametros:

                nuevo_scope.add_variable(param, {"value": {}, "type": "param"})

            for hijo in node.get('body', []):
                _procesar_nodo(hijo, nuevo_scope)

            scope_actual.children.append(nuevo_scope)

        elif tipo == 'object_declaration':
            scope_actual.add_object(node.get('name', 'anonimo'), node)
            
            nuevo_scope = Scope(
                parent=scope_actual,
                start_row=node.get('fila', 1),
                start_col=node.get('columna', 1),
                end_row=node.get('fila_end', 1),
                end_col=node.get('columna_end', 1)
            )
                
            scope_actual.children.append(nuevo_scope)

        elif tipo == 'asignacion':

            vars_ = [lvalue for lvalue in node.get('lvalues', []) if lvalue.get("type", None) == "id"]

            value = {}

            if len(vars_) == 1:
                value = node.get("value", {})

            for var in vars_:
                if var and "value" in var:
                    scope_actual.add_variable(var.get("value", None), {
                        "fila": var.get("fila", None),
                        "columna": var.get("columna", None),
                        "value": value
                    })

        elif tipo == 'use':
            module_name = node.get('module')
            alias = node.get('alias')

            if module_name:
                attributes = get_symbols_from_use(module_name=module_name)

                if alias:
                    # CASO A: Importación con alias (módulos como objetos)
                    objecto = {
                        'type': 'object_declaration',
                        'name': module_name,
                        'attributes': attributes,
                    }
                    scope_actual.add_object(nombre=module_name, objeto=objecto)
                    scope_actual.add_variable(nombre=alias, variable={
                        'value': {
                            'type': 'id',
                            'value': module_name
                        }
                    })
                
        elif tipo == 'selectiveUse':
            module_name = node.get('module')
            symbols = node.get('symbols')

            if module_name and symbols:
                attributes = get_symbols_from_use(module_name=module_name)

                for attr, attr_node in attributes.items():
                    if attr in symbols:
                        inner_node = attr_node.get('value', {})
                        inner_type = inner_node.get('type')

                        if inner_type in ('fun', 'function'):
                            scope_actual.add_funcion(attr, inner_node)
                        elif inner_type == 'object_declaration':
                            scope_actual.add_object(attr, inner_node)
                        else:
                            scope_actual.add_variable(attr, attr_node)

        elif tipo == 'for':

            nuevo_scope = Scope(
                parent=scope_actual,
                start_row=node.get('fila', 1),
                start_col=node.get('columna', 1),
                end_row=node.get('fila_end', 1),
                end_col=node.get('columna_end', 1)
            )

            vars_names = node.get('vars', [])
            sets = node.get('sets', [])
            tuple_pattern = node.get('pattern_type') == 'tuple'

            for index, var in enumerate(vars_names):
                iterable_node = sets[0] if tuple_pattern and sets else (
                    sets[index] if index < len(sets) else {}
                )
                item_type = (
                    _get_collection_item_type(inferences_type(iterable_node, scope_actual))
                    if iterable_node else BaseType(UNKNOW)
                )
                if tuple_pattern:
                    component_types = [
                        candidate.inner_type[index]
                        for candidate in item_type
                        if isinstance(candidate, TupleType) and index < len(candidate.inner_type)
                    ]
                    item_type = _merge_types(component_types) if component_types else BaseType(UNKNOW)
                nuevo_scope.add_variable(
                    var,
                    {"value": {"type": "inferred", "value": item_type}},
                )

            for hijo in node.get('body', []):
                _procesar_nodo(hijo, nuevo_scope)

            scope_actual.children.append(nuevo_scope)

        elif tipo == 'while':

            nuevo_scope = Scope(
                parent=scope_actual,
                start_row=node.get('fila', 1),
                start_col=node.get('columna', 1),
                end_row=node.get('fila_end', 1),
                end_col=node.get('columna_end', 1)
            )

            for hijo in node.get('body', []):
                _procesar_nodo(hijo, nuevo_scope)

            scope_actual.children.append(nuevo_scope)

        elif tipo == 'conditional':

            for branch in node.get('branches', []): 

                fila, columna, fila_end, columna_end = branch.get('positions', (1,1,1,1))

                nuevo_scope = Scope(
                    parent=scope_actual,
                    start_row=fila,
                    start_col=columna,
                    end_row=fila_end,
                    end_col=columna_end
                )

                for hijo in branch.get('body', []):
                    _procesar_nodo(hijo, nuevo_scope)

                scope_actual.children.append(nuevo_scope)

            if node.get('else_body', None):

                fila, columna, fila_end, columna_end = node.get('else_positions', (1,1,1,1))

                nuevo_scope = Scope(
                    parent=scope_actual,
                    start_row=fila,
                    start_col=columna,
                    end_row=fila_end,
                    end_col=columna_end
                )

                for hijo in node.get('else_body', []):
                    _procesar_nodo(hijo, nuevo_scope)

                scope_actual.children.append(nuevo_scope)


    for node in ast:
        _procesar_nodo(node=node, scope_actual=global_scope)

    if mini_scopes:

        mini_scopes_ordenados = sorted(
            mini_scopes,
            key=lambda x: (x['fila_end'] - x['fila'], x['columna_end'] - x['columna']),
            reverse=True
        )

        for ms in mini_scopes_ordenados:

            parent_scope = global_scope.buscar_scope(row=ms['fila'], col=ms['columna'])

            if parent_scope:

                nuevo_mini_scope = Scope(
                    parent=parent_scope,
                    start_row=ms['fila'],
                    start_col=ms['columna'],
                    end_row=ms['fila_end'],
                    end_col=ms['columna_end']
                )

                iterator_vars = ms.get('vars', [])

                for var in iterator_vars:
                    nuevo_mini_scope.add_variable(
                        nombre=var,
                        variable={
                            
                        }
                    )

                parent_scope.children.append(nuevo_mini_scope)

    return global_scope