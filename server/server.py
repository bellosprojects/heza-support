from typing import Dict
import traceback
from pygls.server import LanguageServer
from lsprotocol.types import (
    TEXT_DOCUMENT_DID_OPEN,
    TEXT_DOCUMENT_DID_CHANGE,
    TEXT_DOCUMENT_DOCUMENT_SYMBOL,
    TEXT_DOCUMENT_HOVER,
    TEXT_DOCUMENT_COMPLETION,
    TEXT_DOCUMENT_SEMANTIC_TOKENS_FULL,
    TEXT_DOCUMENT_DEFINITION,
    TEXT_DOCUMENT_SIGNATURE_HELP,
    Hover,
    HoverParams,
    MarkupContent,
    MarkupKind,
    Diagnostic,
    DiagnosticSeverity,
    DiagnosticTag,
    Range,
    Position,
    TextEdit,
    MessageType,
    DocumentSymbolParams,
    CompletionParams,
    CompletionItem,
    CompletionList,
    CompletionItemKind,
    CompletionOptions,
    InsertTextFormat,
    SemanticTokens,
    SemanticTokensLegend,
    SemanticTokensParams,
    SemanticTokensRegistrationOptions,
    Location,
    DefinitionParams,
    SignatureHelp,
    SignatureInformation,
    ParameterInformation,
    SignatureHelpOptions,
    SignatureHelpParams
)

server = LanguageServer("heza-server", "v0.1")

from parser import Parser, ParserError
from lexer import Lexer, LexerError, get_all_id_tokens
from symbols import get_all_symbols, get_all_symbols_from_external_module
from scope import generate_scope_from_ast
from types_inference import inferences_type, TYPE_CACHE
from types_models import ObjectType
import re

ID_START = r"a-zA-Z_𝛼𝛽𝛾𝜖𝜂𝜁𝜃𝜅𝜆𝛿𝜇𝜉𝜎𝜏𝜒𝜓𝜙𝜔𝛬𝛩𝛶𝛷𝛹𝛺𝛥𝛴𝛱𝛤"
ID_CONTINUE = (
    ID_START + r"0-9"
    r"\u2080-\u2089\u2090-\u209C\u1D62-\u1D6A"
    r"\u2070\u00B9\u00B2\u00B3\u2074-\u2079\u2071\u207F"
    r"\u02B0-\u02B8\u02E0-\u02E4\u1D2C-\u1D61"
)
ID_REGEX = re.compile(rf"[{ID_START}][{ID_CONTINUE}]*")

GRIEGAS_CURSIVAS = {
    "alpha": "𝛼", "beta": "𝛽", "gamma": "𝛾", "epsilon": "𝜖", "eta": "𝜂",
    "zeta": "𝜁", "theta": "𝜃", "kappa": "𝜅", "lambda": "𝜆", "delta": "𝛿",
    "mu": "𝜇", "xi": "𝜉", "sigma": "𝜎", "tau": "𝜏", "chi": "𝜒",
    "psi": "𝜓", "phi": "𝜙", "omega": "𝜔", "pi": "𝜋",
    "Lambda": "𝛬", "Theta": "𝛩", "Upsilon": "𝛶", "Phi": "𝛷", "Psi": "𝛹",
    "Omega": "𝛺", "Delta": "𝛥", "Sigma": "𝛴", "Pi": "𝛱", "Gamma": "𝛤",
}

SIMBOLO_A_ASCII = {
    # Griegas cursivas -> nombre ASCII
    **{v: k for k, v in GRIEGAS_CURSIVAS.items()},
    # Subíndices -> ASCII
    '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4',
    '₅': '5', '₆': '6', '₇': '7', '₈': '8', '₉': '9',
    'ₐ': 'a', 'ₑ': 'e', 'ₒ': 'o', 'ₓ': 'x', 'ₕ': 'h',
    'ₖ': 'k', 'ₗ': 'l', 'ₘ': 'm', 'ₙ': 'n', 'ₚ': 'p',
    'ₛ': 's', 'ₜ': 't', 'ᵢ': 'i', 'ᵣ': 'r', 'ᵤ': 'u', 'ᵥ': 'v',
    # Superíndices -> ASCII
    '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4',
    '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9',
    'ᵃ': 'a', 'ᵇ': 'b', 'ᶜ': 'c', 'ᵈ': 'd', 'ᵉ': 'e', 'ᶠ': 'f',
    'ᵍ': 'g', 'ʰ': 'h', 'ⁱ': 'i', 'ʲ': 'j', 'ᵏ': 'k', 'ˡ': 'l',
    'ᵐ': 'm', 'ⁿ': 'n', 'ᵒ': 'o', 'ᵖ': 'p', 'ʳ': 'r', 'ˢ': 's',
    'ᵗ': 't', 'ᵘ': 'u', 'ᵛ': 'v', 'ʷ': 'w', 'ˣ': 'x', 'ʸ': 'y', 'ᶻ': 'z',
    'ᴬ': 'A', 'ᴮ': 'B', 'ᴰ': 'D', 'ᴱ': 'E', 'ᴳ': 'G', 'ᴴ': 'H',
    'ᴵ': 'I', 'ᴶ': 'J', 'ᴷ': 'K', 'ᴸ': 'L', 'ᴹ': 'M', 'ᴺ': 'N',
    'ᴼ': 'O', 'ᴾ': 'P', 'ᴿ': 'R', 'ᵀ': 'T', 'ᵁ': 'U', 'ⱽ': 'V', 'ᵂ': 'W',
}

def _ascii_alias(nombre: str) -> str:
    """Convierte '𝛼₁' -> 'alpha1', 'Aᵀ' -> 'AT' para búsqueda en autocompletado."""
    return "".join(SIMBOLO_A_ASCII.get(ch, ch) for ch in nombre)

def _utf16_len(texto: str) -> int:
    return len(texto.encode("utf-16-le")) // 2

def _utf16_col_a_py(linea: str, utf16_col: int) -> int:
    """Convierte una columna UTF-16 de VS Code a índice de carácter en Python."""
    acc = 0
    for idx, ch in enumerate(linea):
        if acc >= utf16_col:
            return idx
        acc += _utf16_len(ch)
    return len(linea)

def _py_col_a_utf16(linea: str, py_col: int) -> int:
    """Convierte un índice de carácter en Python (0-based) a columna UTF-16 de VS Code."""
    return _utf16_len(linea[:max(0, py_col)])

def extraer_identificador_en_posicion(linea: str, utf16_character: int) -> tuple[str, int, int] | None:
    """Devuelve (nombre_id, col_inicio_utf16, col_fin_utf16) en base 0."""
    py_char = _utf16_col_a_py(linea, utf16_character)
    for match in ID_REGEX.finditer(linea):
        if match.start() <= py_char <= match.end():
            return (
                match.group(0),
                _py_col_a_utf16(linea, match.start()),
                _py_col_a_utf16(linea, match.end()),
            )
    return None


HEZA_GLOBAL_CACHE : Dict[str, Dict] = {}

def _get_ast(source_code: str, uri):
    tokens = Lexer(code=source_code).tokenize()
    ast, usages, mini_scopes = Parser(tokens=tokens).parse_program()

    TYPE_CACHE.clear()
    scope = generate_scope_from_ast(ast=ast['program'], mini_scopes=mini_scopes, document_uri=uri)

    HEZA_GLOBAL_CACHE[uri] = {
        "scope": scope,
        "usages": usages
    }

    return ast

def validar_codigo(ls: LanguageServer, params):
    from scope import resolve_superfunction

    uri = params.text_document.uri
    text_doc = ls.workspace.get_text_document(uri)
    codigo_fuente = text_doc.source
    diagnostics = []

    lineas_doc = codigo_fuente.splitlines()

    def _rango_utf16(fila_1based: int, col_1based: int, longitud_py: int) -> Range:
        linea_idx = max(0, fila_1based - 1)
        linea_str = lineas_doc[linea_idx] if linea_idx < len(lineas_doc) else ""
        py_start = max(0, col_1based - 1)
        start_u16 = _py_col_a_utf16(linea_str, py_start)
        end_u16 = _py_col_a_utf16(linea_str, py_start + longitud_py)
        return Range(
            start=Position(line=linea_idx, character=start_u16),
            end=Position(line=linea_idx, character=end_u16),
        )

    try:
        _ = _get_ast(source_code=codigo_fuente, uri=uri)
        file_info = HEZA_GLOBAL_CACHE.get(uri)

        if not file_info:
            return

        scope = file_info['scope']
        usages = file_info['usages']
        declaraciones_usadas = set()

        for use in usages:
            try:
                fila = use['fila']
                columna = use['columna']
                nombre = use['name']

                actual_scope = scope.buscar_scope(row=fila, col=columna)

                def _buscar_en_cadena_scopes(nombre_simbolo: str):
                    cur = actual_scope
                    found = False
                    before_decl = False
                    decl_pos = None

                    while cur is not None:
                        simbolos = cur.obtener_simbolos_locales()
                        if nombre_simbolo in simbolos['variables']:
                            found = True
                            node_declaration = simbolos['variables'][nombre_simbolo]
                            if node_declaration and "fila" in node_declaration:
                                fila_decl = node_declaration["fila"]
                                col_decl = node_declaration.get("columna", 1)
                                if fila_decl > fila or (fila_decl == fila and col_decl >= columna):
                                    before_decl = True
                                else:
                                    decl_pos = (fila_decl, col_decl)
                            break
                        elif nombre_simbolo in simbolos['funciones'] or nombre_simbolo in simbolos['objetos']:
                            found = True
                            break
                        cur = cur.parent

                    return found, before_decl, decl_pos

                existe, usado_antes_de_declarar, decl_pos = _buscar_en_cadena_scopes(nombre)
                nombre_reportado = nombre
                longitud_rango = len(nombre)

                if not existe:
                    super_match = resolve_superfunction(nombre)
                    if super_match:
                        base_name, _, _ = super_match
                        base_existe, base_antes, base_decl_pos = _buscar_en_cadena_scopes(base_name)
                        if base_existe:
                            existe = True
                            usado_antes_de_declarar = base_antes
                            decl_pos = base_decl_pos
                        else:
                            # El superíndice sí corresponde a una función, pero la variable base no existe:
                            # se resalta y reporta solo la variable base.
                            nombre_reportado = base_name
                            longitud_rango = len(base_name)
                    # Si el superíndice no es una función registrada, se reporta `nombre` completo (`varᵃ`).

                if decl_pos:
                    declaraciones_usadas.add(decl_pos)

                rango = _rango_utf16(fila, columna, longitud_rango)

                if not existe:
                    diagnostics.append(Diagnostic(
                        range=rango,
                        message=f"El identificador '{nombre_reportado}' no esta declarado en este scope.",
                        severity=DiagnosticSeverity.Warning,
                        source="Heza Analyzer"
                    ))
                elif usado_antes_de_declarar:
                    diagnostics.append(Diagnostic(
                        range=rango,
                        message=f"Error de tiempo de ejecucion: La variable '{nombre_reportado}' se usa antes de ser asignada.",
                        severity=DiagnosticSeverity.Error,
                        source="Heza Analyzer"
                    ))

            except Exception:
                ls.show_message_log(
                    msg_type=MessageType.Log,
                    message=f"Error procesando el token '{nombre}' en linea {fila}: {str(traceback.format_exc())}"
                )

        def revisar_variables_no_usadas(scope_):
            simbolos_locales = scope_.obtener_simbolos_locales()
            for nombre_var, nodo_var in simbolos_locales['variables'].items():
                if nodo_var and "fila" in nodo_var:
                    fila_decl, col_decl = nodo_var['fila'], nodo_var.get('columna', 1)
                    if (fila_decl, col_decl) not in declaraciones_usadas:
                        diagnostics.append(Diagnostic(
                            range=_rango_utf16(fila_decl, col_decl, len(nombre_var)),
                            message=f"La variable '{nombre_var}' está declarada pero nunca se lee.",
                            severity=DiagnosticSeverity.Warning,
                            tags=[DiagnosticTag.Unnecessary],
                            source="Heza Linter"
                        ))
            for hijo in scope_.children:
                revisar_variables_no_usadas(hijo)

        revisar_variables_no_usadas(scope)

    except (LexerError, ParserError) as e:
        diagnostics.append(Diagnostic(
            range=_rango_utf16(e.fila, e.columna, 1),
            message=e.mensaje,
            source="HezaParser"
        ))
    except Exception:
        ls.show_message_log(msg_type=MessageType.Error, message=f"Error en validación: {traceback.format_exc()}")

    ls.publish_diagnostics(text_doc.uri, diagnostics)

def _completion_word_range(linea: str, row: int, character: int) -> Range:
    pos = extraer_identificador_en_posicion(linea, character)
    if pos:
        _, start, end = pos
    else:
        start = end = character

    return Range(
        start=Position(line=row, character=start),
        end=Position(line=row, character=end),
    )

def _function_completion_item(
    name: str, function_node: dict, line: str, row: int, character: int
) -> CompletionItem:
    params = function_node.get('params', function_node.get('args', []))
    params_str = ", ".join(params)
    snippet_args = ", ".join(
        f"${{{index}:{param}}}" for index, param in enumerate(params, start=1)
    )
    word_range = _completion_word_range(line, row, character)
    has_call_parenthesis = line[word_range.end.character:].lstrip().startswith('(')
    insert_text = name if has_call_parenthesis else f"{name}({snippet_args})"

    return CompletionItem(
        label=name,
        kind=CompletionItemKind.Function,
        detail=f"fun {name}({params_str})",
        text_edit=TextEdit(range=word_range, new_text=insert_text),
        insert_text_format=InsertTextFormat.Snippet,
    )


def _object_completion_item(
    name: str, object_node: dict, line: str, row: int, character: int
) -> CompletionItem:
    attributes = object_node.get('attributes', {})
    attribute_names = list(attributes.keys())
    attribute_snippet = ",\n".join(
        f"\t{attribute} = ${{{index}:{attribute}}}"
        for index, attribute in enumerate(attribute_names, start=1)
    )
    word_range = _completion_word_range(line, row, character)
    has_initializer = line[word_range.end.character:].lstrip().startswith('{')
    insert_text = name
    if attribute_names and not has_initializer:
        insert_text += " {\n" + attribute_snippet + "\n}"

    return CompletionItem(
        label=name,
        kind=CompletionItemKind.Class,
        detail=f"object: {name}",
        documentation=(
            "Atributos:\n- " + "\n- ".join(attribute_names)
            if attribute_names
            else "Sin atributos"
        ),
        text_edit=TextEdit(range=word_range, new_text=insert_text),
        insert_text_format=InsertTextFormat.Snippet,
    )


@server.feature(TEXT_DOCUMENT_COMPLETION, CompletionOptions(trigger_characters=['.', '"', '{', ',']))
def proveer_autocompletado(ls: LanguageServer, params: CompletionParams):

    row = params.position.line + 1
    col = params.position.character + 1

    uri = params.text_document.uri
    document = ls.workspace.get_text_document(uri)

    file_info = HEZA_GLOBAL_CACHE.get(uri)
    global_scope = file_info['scope'] if file_info else None
    scope_actual = global_scope.buscar_scope(row=row, col=col) if global_scope else None
    simbolos = scope_actual.obtener_simbolos_visibles() if scope_actual else {'variables': {}, 'funciones': {}, 'objetos': {}}

    items = []
    linea_texto = document.lines[row - 1]
    py_col = _utf16_col_a_py(linea_texto, params.position.character)
    linea_hasta_cursor_raw = linea_texto[:py_col]
    text_hasta_cursor = linea_hasta_cursor_raw.strip()

    import re
    import os
    from urllib.parse import urlparse, unquote
    from lsprotocol.types import CompletionItemLabelDetails

    # =========================================================================
    # EXTRACTOR DE RUTAS BASE (Centralizado para evitar sugerir el propio archivo)
    # =========================================================================
    parsed_uri = urlparse(uri)
    nombre_archivo_actual = os.path.basename(unquote(parsed_uri.path))
    base_dir = os.path.dirname(unquote(parsed_uri.path))
    if base_dir.startswith('/') and os.name == 'nt':
        base_dir = base_dir[1:] # Fix para rutas en Windows

    # =========================================================================
    # CONTEXTO A: Autocompletado de Rutas de Archivos (use "..." o from "...")
    # =========================================================================
    match_path = re.search(r'(?:use|from)\s+"([^"]*)$', linea_hasta_cursor_raw)
    if match_path:
        path_typed = match_path.group(1) # Ej: "modulos/util" o ""
        
        # Separamos el directorio base del prefijo que está escribiendo el usuario
        dir_part = os.path.dirname(path_typed)
        target_dir = os.path.abspath(os.path.join(base_dir, dir_part))

        if os.path.exists(target_dir) and os.path.isdir(target_dir):
            try:
                for entry in os.listdir(target_dir):
                    # CORRECCIÓN: Ignoramos archivos ocultos Y el propio archivo actual
                    if entry.startswith('.') or entry == nombre_archivo_actual: 
                        continue
                        
                    full_entry_path = os.path.join(target_dir, entry)
                    
                    if os.path.isdir(full_entry_path):
                        items.append(CompletionItem(
                            label=entry,
                            kind=CompletionItemKind.Folder,
                            detail="Carpeta de módulos"
                        ))
                    elif entry.endswith('.hz'):
                        items.append(CompletionItem(
                            label=entry.split('.hz')[0],
                            kind=CompletionItemKind.Module,
                            detail="Módulo Heza"
                        ))
            except Exception:
                pass
                
        return CompletionList(is_incomplete=False, items=items)

    # =========================================================================
    # CONTEXTO B: Autocompletado de Símbolos Selectivos ({ symbol1, ... })
    # =========================================================================
    match_braces = re.search(r'use\s*\{([^}]*)$', linea_hasta_cursor_raw)
    if match_braces:
        # Buscamos en toda la línea si ya existe la cláusula 'from "modulo"'
        match_from = re.search(r'from\s+"([^"]+)"', linea_texto)
        
        if match_from:
            # -----------------------------------------------------------------
            # Caso B1: El usuario ya especificó el módulo al final
            # -----------------------------------------------------------------
            modulo_relativo = match_from.group(1)
            try:
                simbolos_modulo = get_all_symbols_from_external_module(modulo_relativo) 
                for sym_name, sym_type in simbolos_modulo.items():
                    items.append(CompletionItem(
                        label=sym_name,
                        kind=CompletionItemKind.Field,
                        detail=f"Módulo: {modulo_relativo}",
                        label_details=CompletionItemLabelDetails(
                            description=sym_type.__str__()
                        )
                    ))
            except Exception:
                pass
        else:
            # -----------------------------------------------------------------
            # Caso B2: NO hay módulo aún -> Escaneo recursivo (Estilo TypeScript)
            # -----------------------------------------------------------------
            try:
                # Caminamos por el directorio actual y todas sus subcarpetas
                for root, dirs, files in os.walk(base_dir):
                    for file in files:
                        # Solo procesamos otros archivos .hz (evitando el propio archivo)
                        if file.endswith('.hz') and file != nombre_archivo_actual:
                            full_file_path = os.path.join(root, file)
                            
                            # Calculamos la ruta relativa respecto a donde está el usuario
                            rel_path = os.path.relpath(full_file_path, base_dir)
                            # Normalizamos barras de Windows a barras de importación / y quitamos extensión
                            rel_path_clean = rel_path.replace('\\', '/').rsplit('.hz', 1)[0]
                            
                            # Construimos el prefijo relativo limpio (ej: "./math" o "./utils/format")
                            modulo_relativo = f"./{rel_path_clean}"
                            
                            # Obtenemos el diccionario { nombre: tipo } usando tu función
                            simbolos_modulo = get_all_symbols_from_external_module(modulo_relativo)
                            
                            for sym_name, sym_type in simbolos_modulo.items():
                                items.append(CompletionItem(
                                    label=sym_name,
                                    kind=CompletionItemKind.Field,
                                    detail=f"Auto-importar desde {modulo_relativo}",
                                    label_details=CompletionItemLabelDetails(
                                        description=sym_type.__str__()
                                    ),
                                    # EL TRUCO: Modificamos el texto desde el cursor hasta el fin de la línea actual
                                    text_edit=TextEdit(
                                        range=Range(
                                            start=Position(line=row - 1, character=col - 1),
                                            end=Position(line=row - 1, character=len(linea_texto))
                                        ),
                                        # Inserta el símbolo, cierra la llave y escribe el origen automáticamente
                                        new_text=f"{sym_name} }} from \"{modulo_relativo}\""
                                    )
                                ))
            except Exception:
                pass
                
        return CompletionList(is_incomplete=False, items=items)

    # =========================================================================
    # CONTEXTO C: Acceso a Atributos Aninados (obj.attr1.attr2)
    # =========================================================================
    if text_hasta_cursor.endswith('.') and scope_actual:
        match = re.search(rf'([{ID_START}][{ID_CONTINUE}]*(?:\.[{ID_START}][{ID_CONTINUE}]*)*)\.$', text_hasta_cursor)
        if match:
            cadena_completa = match.group(1)
            partes = cadena_completa.split('.')

            base_name = partes[0]
            current_types = inferences_type({"type": "id", "value": base_name}, scope_actual)
            error_en_cadena = False

            for attr_name in partes[1:]:
                next_types = set()
                for t in current_types:
                    if isinstance(t, ObjectType):
                        class_name = t.object_name
                        
                        # CAMBIO 1: Búsqueda profunda de la definición del objeto intermedio
                        obj_def = scope_actual.buscar_objeto_definicion(class_name)
                        if obj_def and isinstance(obj_def, dict):
                            atributos = obj_def.get('attributes', {})
                            if attr_name in atributos:
                                attr_node = atributos[attr_name].get('value') if isinstance(atributos[attr_name], dict) else atributos[attr_name]
                                tipos_atributo = inferences_type(attr_node, scope_actual)
                                next_types = next_types.union(tipos_atributo)
                if not next_types:
                    error_en_cadena = True
                    break
                current_types = next_types

            if not error_en_cadena:
                for t in current_types:
                    if isinstance(t, ObjectType):
                        class_name = t.object_name
                        
                        # CAMBIO 2: Búsqueda profunda para obtener el objeto final y listar sus miembros
                        obj_def = scope_actual.buscar_objeto_definicion(class_name)
                        if obj_def and isinstance(obj_def, dict):
                            atributos = obj_def.get('attributes', {})

                            for final_attr_name, attr_info in atributos.items():
                                nodo_atributo = attr_info.get('value', {}) if isinstance(attr_info, dict) else attr_info
                                tipos_inf = inferences_type(nodo_atributo, scope_actual)
                                tipo_renderizado = tipos_inf.__str__()

                                items.append(CompletionItem(
                                    label=final_attr_name,
                                    kind=CompletionItemKind.Property,
                                    detail=f": {tipo_renderizado}",
                                    label_details=CompletionItemLabelDetails(
                                        description=f"de {class_name}"
                                    )
                                ))
        return CompletionList(is_incomplete=False, items=items)

    # =========================================================================
    # CONTEXTO D: Ámbito General (Variables, Funciones y Objetos locales/globales)
    # =========================================================================
    else:
        word_range = _completion_word_range(linea_texto, row - 1, col - 1)

        if scope_actual:
            for var_name, var_data in simbolos["variables"].items():
                alias = _ascii_alias(var_name)
                tipo_str = inferences_type(var_data.get('value'), scope_actual).__str__()
                items.append(CompletionItem(
                    label=var_name if alias == var_name else f"{var_name}  ({alias})",
                    filter_text=f"{var_name} {alias}",
                    kind=CompletionItemKind.Variable,
                    detail=f"Variable: {tipo_str}",
                    text_edit=TextEdit(range=word_range, new_text=var_name),
                ))

        # 2. Funciones (soporta buscar '𝜆_max()' escribiendo 'lambdamax')
        for func_name, func_node in simbolos["funciones"].items():
            item = _function_completion_item(
                name=func_name,
                function_node=func_node,
                line=linea_texto,
                row=row - 1,
                character=col - 1,
            )
            alias = _ascii_alias(func_name)
            if alias != func_name:
                item.label = f"{func_name}  ({alias})"
                item.filter_text = f"{func_name} {alias}"
            items.append(item)

        # 3. Objetos (soporta buscar '𝛺_sys' escribiendo 'Omegasys')
        for obj_name, obj_node in simbolos["objetos"].items():
            item = _object_completion_item(
                name=obj_name,
                object_node=obj_node,
                line=linea_texto,
                row=row - 1,
                character=col - 1,
            )
            alias = _ascii_alias(obj_name)
            if alias != obj_name:
                item.label = f"{obj_name}  ({alias})"
                item.filter_text = f"{obj_name} {alias}"
            items.append(item)

        # 4. Griegas cursivas base (para declarar nuevas variables como 'alpha' -> '𝛼')
        for nombre_griega, simbolo in GRIEGAS_CURSIVAS.items():
            items.append(CompletionItem(
                label=f"{nombre_griega} → {simbolo}",
                filter_text=nombre_griega,
                sort_text=f"z_{nombre_griega}",
                kind=CompletionItemKind.Constant,
                detail=f"Símbolo matemático {simbolo}",
                text_edit=TextEdit(range=word_range, new_text=simbolo),
            ))

    return CompletionList(is_incomplete=False, items=items)

@server.feature(TEXT_DOCUMENT_SIGNATURE_HELP, SignatureHelpOptions(trigger_characters=['(', ',']))
def proveer_ayuda_firma(ls: LanguageServer, params: SignatureHelpParams):

    uri = params.text_document.uri
    document = ls.workspace.get_text_document(uri)

    fila = params.position.line
    columna = params.position.character

    linea = document.lines[fila]

    texto_hasta_cursor = linea[:columna].strip()

    if not texto_hasta_cursor:
        return None

    match = re.search(rf'([{ID_START}][{ID_CONTINUE}]*)\s*\(([^)]*)$', texto_hasta_cursor)

    if not match: return None

    nombre_funcion = match.group(1)
    argumentos_escritos = match.group(2)

    parametro_activo = argumentos_escritos.count(",")

    global_scope = HEZA_GLOBAL_CACHE.get(uri, {}).get("scope")

    if not global_scope:
        return None
    
    scope_actual = global_scope.buscar_scope(row=fila + 1, col = columna + 1)
    simbolos = scope_actual.obtener_simbolos_visibles()

    if nombre_funcion not in simbolos['funciones']:
        return None
    
    node_func = simbolos['funciones'][nombre_funcion]
    parametros = node_func.get('params', node_func.get('args', []))

    total_params = len(parametros)
    if total_params > 0:
        parametro_activo = min(argumentos_escritos.count(","), total_params - 1)
    else:
        parametro_activo = 0

    firma_str = f"{nombre_funcion}("
    parametros_info = []

    for i, p in enumerate(parametros):
        inicio_idx = len(firma_str)
        firma_str += p
        fin_idx = len(firma_str)

        parametros_info.append(
            ParameterInformation(
                label=(inicio_idx, fin_idx)
            )
        )

        if i < total_params - 1:
            firma_str += ", "

    firma_str += ")"

    docstring_texto = ""

    if 'docstring' in node_func:
        docstring_texto = node_func['docstring']

    elif 'fila' in node_func:
        docstring_texto = extraer_docstring(document.source,  node_func['fila'])

    firma_info = SignatureInformation(
        label=firma_str,
        parameters=parametros_info,
        active_parameter=parametro_activo,
        documentation=MarkupContent(
            kind=MarkupKind.Markdown,
            value=docstring_texto if docstring_texto else f"Firma de la funcion '{nombre_funcion}'"
        )
    )

    return SignatureHelp(
        signatures=[firma_info],
        active_signature=0,
        active_parameter=parametro_activo
    )

@server.feature(TEXT_DOCUMENT_DEFINITION)
def proveer_definicion(ls: LanguageServer, params: DefinitionParams):

    uri = params.text_document.uri
    document = ls.workspace.get_text_document(uri)
    
    palabra_bajo_cursor = extraer_identificador_en_posicion(document.lines[params.position.line], params.position.character)
    if not palabra_bajo_cursor:
        return None

    palabra_bajo_cursor = palabra_bajo_cursor[0]
    
    row = params.position.line + 1
    col = params.position.character + 1

    file_info = HEZA_GLOBAL_CACHE.get(uri)
    if not file_info:
        return None
        
    scope_actual = file_info['scope'].buscar_scope(row=row, col=col)
    simbolos = scope_actual.obtener_simbolos_visibles()

    nodo_destino = None
    target_uri = uri

    if palabra_bajo_cursor in simbolos["funciones"]:
        nodo_destino = simbolos["funciones"][palabra_bajo_cursor]
    elif palabra_bajo_cursor in simbolos["objetos"]:
        nodo_destino = simbolos["objetos"][palabra_bajo_cursor]
    elif palabra_bajo_cursor in simbolos["variables"]:
        var_info = simbolos['variables'][palabra_bajo_cursor]
        nodo_destino = var_info.get('value') if isinstance(var_info, dict) else var_info
    else:
        from scope import resolve_superfunction
        super_match = resolve_superfunction(palabra_bajo_cursor)
        if super_match:
            base_name, _, _ = super_match
            if base_name in simbolos["variables"]:
                var_info = simbolos["variables"][base_name]
                nodo_destino = var_info.get('value') if isinstance(var_info, dict) else var_info
                palabra_bajo_cursor = base_name

    if nodo_destino:
        if isinstance(nodo_destino, dict) and 'uri' in nodo_destino:
            target_uri = nodo_destino['uri']

        if "fila" in nodo_destino:
            linea_def = nodo_destino["fila"] - 1
            col_def = max(0, nodo_destino.get("columna", 1) - 1)

            rango_destino = Range(
                start=Position(line=linea_def, character=col_def),
                end=Position(line=linea_def, character=col_def + len(palabra_bajo_cursor))
            )
            return Location(uri=target_uri, range=rango_destino)

    return None

def extraer_docstring(source_code: str, linea_declaracion: int, simbolo='~') -> str:
    lineas = source_code.splitlines()
    docstring = []
    
    # linea_declaracion suele venir en base-1 del AST. 
    # Para leer la línea ANTERIOR a la declaración en un array base-0:
    idx = linea_declaracion - 2 
    
    while idx >= 0 and idx < len(lineas):
        linea = lineas[idx].strip()
        
        # Si la línea es un comentario, la guardamos
        if linea.startswith(simbolo):
            texto_limpio = linea[len(simbolo):].strip()
            docstring.insert(0, texto_limpio) # Insertamos al principio para mantener el orden
            idx -= 1
        # Si chocamos con otra cosa (código), significa que terminó el docstring
        else:
            break
            
    return "\n".join(docstring) if docstring else ""

@server.feature(TEXT_DOCUMENT_HOVER)
def proveer_hover(ls: LanguageServer, params: HoverParams):
    from scope import resolve_superfunction

    uri = params.text_document.uri
    document = ls.workspace.get_text_document(uri)

    linea_str = document.lines[params.position.line]
    info_id = extraer_identificador_en_posicion(linea_str, params.position.character)

    if not info_id:
        return None

    palabra_bajo_cursor, col_inicio_utf16, _ = info_id
    py_col = _utf16_col_a_py(linea_str, params.position.character)
    py_start_id = _utf16_col_a_py(linea_str, col_inicio_utf16)
    py_end_id = py_start_id + len(palabra_bajo_cursor)

    row = params.position.line + 1
    col = params.position.character + 1

    file_info = HEZA_GLOBAL_CACHE.get(uri)
    if not file_info:
        return None

    scope_actual = file_info['scope'].buscar_scope(row=row, col=col)
    if not scope_actual:
        return None

    simbolos = scope_actual.obtener_simbolos_visibles()

    markdown_result = ""
    target_source_code = document.source

    def obtener_codigo_fuente_nodo(nodo):
        nonlocal target_source_code
        if isinstance(nodo, dict) and 'uri' in nodo and nodo['uri'] != uri:
            try:
                ext_doc = ls.workspace.get_text_document(nodo['uri'])
                if ext_doc and ext_doc.source:
                    target_source_code = ext_doc.source
            except Exception:
                pass

    super_match = resolve_superfunction(palabra_bajo_cursor)
    if super_match:
        base_name, _, super_info = super_match
        sobre_superindice = (py_col == py_end_id - 1)
        if sobre_superindice and scope_actual.buscar_simbolo(nombre=base_name):
            doc_texto = super_info.get("doc", "")
            tipo_retorno = super_info.get("type", "any")
            markdown_result = f"```heza\n{palabra_bajo_cursor} -> {tipo_retorno}\n```"
            if doc_texto:
                markdown_result += f"\n---\n{doc_texto}"
            return Hover(
                contents=MarkupContent(
                    kind=MarkupKind.Markdown,
                    value=markdown_result
                )
            )

    if palabra_bajo_cursor in simbolos["funciones"]:
        nodo_func = simbolos["funciones"][palabra_bajo_cursor]
        obtener_codigo_fuente_nodo(nodo_func)
        params_str = ", ".join(nodo_func.get('params', nodo_func.get('args', [])))

        markdown_result = f"```heza\nfun {palabra_bajo_cursor}({params_str})\n```\n"

        if 'docstring' in nodo_func:
            markdown_result += f"---\n{nodo_func['docstring']}"
        elif 'fila' in nodo_func:
            doc = extraer_docstring(target_source_code, nodo_func['fila'])
            if doc:
                markdown_result += f"---\n{doc}"

    elif palabra_bajo_cursor in simbolos["objetos"]:
        nodo_obj = simbolos["objetos"][palabra_bajo_cursor]
        obtener_codigo_fuente_nodo(nodo_obj)

        markdown_result = f"```heza\nobject {palabra_bajo_cursor}\n```\n"

        if 'docstring' in nodo_obj:
            doc = nodo_obj['docstring']
            markdown_result += f"---\n{doc}"
        elif 'fila' in nodo_obj:
            doc = extraer_docstring(target_source_code, nodo_obj['fila'])
            if doc:
                markdown_result += f"---\n{doc}"

    elif palabra_bajo_cursor in simbolos["variables"]:
        var_info = simbolos['variables'][palabra_bajo_cursor]
        obtener_codigo_fuente_nodo(var_info)

        if var_info.get('type') == 'param':
            tipo_str = "parametro"
        else:
            tipo_str = inferences_type(simbolos['variables'][palabra_bajo_cursor].get('value'), scope=scope_actual).__str__()

        markdown_result = f"""#### Variable local: `{palabra_bajo_cursor}`\n\n```heza\n{tipo_str}\n```"""

    if markdown_result:
        return Hover(
            contents=MarkupContent(
                kind=MarkupKind.Markdown,
                value=markdown_result
            )
        )

TOKENS_TYPES = ['variable', 'function', 'class', 'property', 'parameter']
TOKENS_MODIFIERS = ['declaration', 'definition']

leyenda_semantica = SemanticTokensLegend(
    token_types=TOKENS_TYPES,
    token_modifiers=TOKENS_MODIFIERS
)

@server.feature(TEXT_DOCUMENT_SEMANTIC_TOKENS_FULL, SemanticTokensRegistrationOptions(legend=leyenda_semantica, full=True))
def proveer_resaltado_semantico(ls: LanguageServer, params: SemanticTokensParams):

    uri = params.text_document.uri
    source_code = ls.workspace.get_text_document(uri).source
    lineas_src = source_code.splitlines()

    tokens = []
    try:
        tokens = Lexer(code=source_code).tokenize()
    except Exception:
        pass

    identificadores = get_all_id_tokens(tokens=tokens)

    data = []
    linea_anterior = 0
    col_anterior = 0

    file_info = HEZA_GLOBAL_CACHE.get(uri)

    from scope import resolve_superfunction

    if file_info:
        global_scope = file_info['scope']

        for _, nombre, fila, col in identificadores:
            linea_actual = fila - 1
            linea_str = lineas_src[linea_actual] if linea_actual < len(lineas_src) else ""
            py_start = max(0, col - 1)

            scope_actual = global_scope.buscar_scope(row=fila, col=col)
            if not scope_actual:
                scope_actual = global_scope

            simbolos = scope_actual.obtener_simbolos_visibles()

            # Lista de (py_offset_inicio, longitud_py, tipo_token_str)
            segmentos: list[tuple[int, int, str]] = []

            if nombre in simbolos["funciones"]:
                segmentos.append((0, len(nombre), 'function'))
            elif nombre in simbolos["objetos"]:
                segmentos.append((0, len(nombre), 'class'))
            elif nombre in simbolos["variables"]:
                segmentos.append((0, len(nombre), 'variable'))
            else:
                super_match = resolve_superfunction(nombre)
                if super_match:
                    base_name, suffix, _ = super_match
                    if (
                        base_name in simbolos["variables"]
                        or base_name in simbolos["funciones"]
                        or base_name in simbolos["objetos"]
                    ):
                        segmentos.append((0, len(base_name), 'variable'))
                        segmentos.append((len(base_name), len(suffix), 'function'))

            for seg_offset, seg_len, tipo_str in segmentos:
                tipo_token = TOKENS_TYPES.index(tipo_str)
                col_actual_utf16 = _py_col_a_utf16(linea_str, py_start + seg_offset)
                longitud_utf16 = _utf16_len(nombre[seg_offset:seg_offset + seg_len])

                delta_linea = linea_actual - linea_anterior
                if delta_linea > 0:
                    delta_col = col_actual_utf16
                else:
                    delta_col = col_actual_utf16 - col_anterior

                data.extend([delta_linea, delta_col, longitud_utf16, tipo_token, 0])

                linea_anterior = linea_actual
                col_anterior = col_actual_utf16

    return SemanticTokens(data=data)


@server.feature(TEXT_DOCUMENT_DID_OPEN)
def al_abrir(ls, params):
    validar_codigo(ls, params)

@server.feature(TEXT_DOCUMENT_DID_CHANGE)
def al_escribir(ls, params):
    validar_codigo(ls, params)

@server.feature(TEXT_DOCUMENT_DOCUMENT_SYMBOL)
def al_pedir_simbolos(ls: LanguageServer, params: DocumentSymbolParams):
    symbols = []

    try:
        uri = params.text_document.uri
        text_doc = ls.workspace.get_text_document(uri)
        codigo_fuente = text_doc.source

        ast = _get_ast(source_code=codigo_fuente, uri=uri)['program']

        symbols = get_all_symbols(ast=ast)

        return symbols
    
    except (ParserError, LexerError) as _:
        pass

    except Exception as e:
        import traceback

        ls.show_message_log(
            msg_type=MessageType.Log,
            message=f"Error en Outline: {str(e)}\n{traceback.format_exc()}"
        )

        return []

if __name__ == '__main__':
    server.start_io()