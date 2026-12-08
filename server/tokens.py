MATHS_IDS = [
    '𝛼',
    '𝛽',
    '𝛾',
    '𝜖',
    '𝜂',
    '𝜁',
    '𝜃',
    '𝜅',
    '𝜆',
    '𝛿',
    '𝜇',
    '𝜉',
    '𝜎',
    '𝜏',
    '𝜒',
    '𝜓',
    '𝜙',
    '𝜔',
    '𝛬',
    '𝛩',
    '𝛶',
    '𝛷',
    '𝛹',
    '𝛺',
    '𝛥',
    '𝛴',
    '𝛱',
    '𝛤',
    '𝜋',
]

extra_ids = "".join(MATHS_IDS)

SUB_SUPER = (
    r"\u2080-\u2089"                          
    r"\u2090-\u209C"
    r"\u1D62-\u1D6A"
    r"\u2070\u00B9\u00B2\u00B3\u2074-\u2079"
    r"\u2071\u207F"
    r"\u02B0-\u02B8\u02E0-\u02E4"
    r"\u1D2C-\u1D61"
)

tokens = [

    #identificadores
    ('ID', rf'[a-zA-Z_{extra_ids}][a-zA-Z0-9_{extra_ids}{SUB_SUPER}]*'),

    #Signos
    ('ADD', r'←'),
    ('THEN', r'→'),
    ('IN', r'∈'),
    ('NOTIN', r'∉'),
    ('DEL', r'\\'),
    ('AND', r'∧'),
    ('OR', r'∨'),
    ('NOT', r'¬'),
    ('SQRT', r'√'),
    ('NULL', r'∅'),
    ('FOREACH', r'∀'),
    ('EXIST', r'∃'),
    ('SUBJET', r'⊂'),
    ('DIFFERENT', r'≠'),
    ('SUMMATION', r'∑'),
    ('PRODUCTION', r'∏'),
    ('INFINITE', r'∞'),
    ('INDETERMINATE', r'∄'),
    ('PARTIAL', r'∂'),
    ('INTEGRAL', r'∫'),
    ('UNION', r'∪'),
    ('INTERSECTION', r'⋂'),
    ('SIMETRIC_DIFFERENCE', r'Δ'),
    ('NABLA', r'∇'),
    ('CROSS', r'⨉'),
    ('DOT', r'∙'),
    
    #Patrones
    ('NUMBER', r'\d+(\.\d+)?([eE][+-]\d+)?'),
    ('TEXT', r'"([^"]*)"'),
    ('EXPRESION', r"'([^']*)'"),

    #\t \n ESP
    ('IGNORAR', r'\s'),

    #Comentarios
    ('COMENTARIO', r'~(.*)'),

    #Operadores
    ('COMPARACION', r'=='),
    ('ASIGNACION', r'='),
    ('MAYORE',r'>='),
    ('MENORE',r'<='),
    ('PIPE', r'>>'),
    ('UNPIPE', r'<<'),
    #('Q', r'\?'),
    #('DOUBLEEXC', r'!!'),
    ('EXC', r'!'),
    ('MENOR',r'<'),
    ('MAYOR',r'>'),
    ('SUMA',r'\+'),
    ('RESTA',r'-'),
    ('MULTIPLICACION',r'\*'),
    ('DIVISION',r'/'),
    ('MOD',r'%'),
    ('POW',r'\^'),
    ('DPUNTO', r'\.\.'),
    ('PUNTO', r'\.'),
    ('COMA', r','),
    ('ARROBA', r'@'),
    ('REFERENCE', r'&'),
    ('DOUBLE', r':'),
    ('OPENP', r'\('),
    ('CLOSEP', r'\)'),
    ('OPENC', r'\['),
    ('CLOSEC', r'\]'), 
    ('OPENL', r'\{'),
    ('CLOSEL', r'\}'),
    #('DOLLAR', r'\$'),
    ('BARRA', r'\|') 
]

ExpresionValues = [
    'ID',
    'TEXT',
    'NUMBER',
    'ESP',
    'LINE',
    'TAB',
    'FALSE',
    'TRUE',
    'OPENP',
    'OPENC',
    'RESTA',
    'SUMA',
    'NOT',
    'TRACE',
    'SQRT',
    'SUMMATION',
    'NULL',
    'BARRA',
    'EXC',
    'OPENL',
    'FOREACH',
    'EXIST',
    'INFINITE',
    'PRODUCTION',
    'EXPRESION',
    'DERIVATIVE',
    'INTEGRAL',
    'REFERENCE',
    'INDETERMINATE',
    'LINE',
    'ARROBA',
    'IF',
    'NABLA'
]

#palabras clave
keyword = [
    'if',
    'else',
    'return',
    'while',
    'null',
    'use',
    'copy',
    'fun',
    'do',
    'stop',
    'object',
    'from',
    'as'
]

#Constantes
constant = [
    'true',
    'false'
]