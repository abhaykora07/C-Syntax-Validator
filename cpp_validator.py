import ply.lex as lex
import ply.yacc as yacc
import sys

# --- GLOBAL FLAG FOR ERROR TRACKING ---
syntax_error_occurred = False 

# --- 1. Lexer (Token Definitions) ---

tokens = [
    'NAME', 'NUMBER', 'ASSIGN', 'SEMICOLON', 
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE',
    'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE',
    'LT', 'GT', 'EQUAL', 'NOT_EQUAL',
    'AND', 'OR'
]

# Keywords (types and control flow)
reserved = {
    'int': 'INT_TYPE',
    'float': 'FLOAT_TYPE',
    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE',
    'for': 'FOR',
    'do': 'DO',
}

tokens.extend(reserved.values())

# Regular expression rules for simple tokens
t_PLUS      = r'\+'
t_MINUS     = r'-'
t_TIMES     = r'\*'
t_DIVIDE    = r'/'
t_ASSIGN    = r'='
t_SEMICOLON = r';'
t_LPAREN    = r'\('
t_RPAREN    = r'\)'
t_LBRACE    = r'{'
t_RBRACE    = r'}'
t_LT        = r'<'
t_GT        = r'>'
t_EQUAL     = r'=='
t_NOT_EQUAL = r'!='
t_AND       = r'&&'
t_OR        = r'\|\|'
t_ignore    = ' \t' 

# Rule for identifiers (NAMES) and reserved words
def t_NAME(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'NAME')
    return t

def t_NUMBER(t):
    r'\d+(\.\d*)?([Ee][+-]?\d+)?'
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    print(f"Illegal character '{t.value[0]}' at line {t.lexer.lineno}")
    t.lexer.skip(1)

lexer = lex.lex()

# --- 2. Parser (Context-Free Grammar Rules) ---

precedence = (
    ('left', 'OR'),
    ('left', 'AND'),
    ('left', 'EQUAL', 'NOT_EQUAL', 'LT', 'GT'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE'),
)

# Top level: program is a sequence of statements
def p_program_statements(p):
    'program : statement program'
    pass

def p_program_empty(p):
    'program : empty'
    pass

# Core Statement Rule (FIXED: Comments removed from multi-line string)
def p_statement(p):
    '''statement : declaration
                 | assignment_stmt
                 | if_stmt
                 | while_loop
                 | for_loop
                 | do_while_loop
                 | block'''
    pass

# Declaration
def p_declaration(p):
    '''declaration : type NAME SEMICOLON
                   | type NAME ASSIGN expression SEMICOLON'''
    print(f"[Grammar Match]: Found Declaration: {p[1]} {p[2]}")

# Assignment
def p_assignment_stmt(p):
    'assignment_stmt : NAME ASSIGN expression SEMICOLON'
    print(f"[Grammar Match]: Found Assignment: {p[1]} = ...")

# Type
def p_type(p):
    '''type : INT_TYPE
            | FLOAT_TYPE'''
    p[0] = p[1]

# BLOCK: { program }
def p_block(p):
    'block : LBRACE program RBRACE'
    print("[Grammar Match]: Found Code Block { ... }")

# IF Statement
def p_if_stmt_simple(p):
    'if_stmt : IF LPAREN condition RPAREN statement'
    print("[Grammar Match]: Found IF statement")

def p_if_stmt_else(p):
    'if_stmt : IF LPAREN condition RPAREN statement ELSE statement'
    print("[Grammar Match]: Found IF-ELSE statement")

# WHILE Loop
def p_while_loop(p):
    'while_loop : WHILE LPAREN condition RPAREN statement'
    print("[Grammar Match]: Found WHILE loop")

# FOR Loop
def p_for_loop(p):
    'for_loop : FOR LPAREN for_init SEMICOLON condition SEMICOLON for_iteration RPAREN statement'
    print("[Grammar Match]: Found FOR loop")

def p_for_init(p):
    '''for_init : declaration_no_semi
                | assignment_stmt_no_semi
                | empty'''
    pass

def p_for_iteration(p):
    '''for_iteration : assignment_stmt_no_semi
                     | expression
                     | empty'''
    pass

# DO-WHILE Loop
def p_do_while_loop(p):
    'do_while_loop : DO statement WHILE LPAREN condition RPAREN SEMICOLON'
    print("[Grammar Match]: Found DO-WHILE loop")

# Helper Rules for FOR Loop without trailing SEMICOLON
def p_declaration_no_semi(p):
    '''declaration_no_semi : type NAME
                           | type NAME ASSIGN expression'''
    pass

def p_assignment_stmt_no_semi(p):
    'assignment_stmt_no_semi : NAME ASSIGN expression'
    pass

# CONDITION
def p_condition_compare(p):
    '''condition : expression LT expression
                 | expression GT expression
                 | expression EQUAL expression
                 | expression NOT_EQUAL expression
                 | condition AND condition
                 | condition OR condition
                 | LPAREN condition RPAREN'''
    pass

def p_condition_expression(p):
    'condition : expression'
    pass

# EXPRESSIONS (Arithmetic)
def p_expression_binop(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression
                  | factor'''
    pass

def p_factor_value(p):
    '''factor : NUMBER
              | NAME'''
    pass

def p_factor_group(p):
    'factor : LPAREN expression RPAREN'
    pass

# Empty Production
def p_empty(p):
    'empty :'
    pass

# Error rule for bad syntax
def p_error(p):
    global syntax_error_occurred
    syntax_error_occurred = True
    if p:
        print(f"❌ SYNTAX ERROR: Unexpected token '{p.value}' at line {p.lineno}")
    else:
        print("❌ SYNTAX ERROR: Incomplete statement or error near EOF")

parser = yacc.yacc()

# --- 3. Interactive Terminal Loop ---

if __name__ == '__main__':
    print("==============================================")
    print("C++ Full Control Flow Syntax Validator (PLY)")
    print("Supports: if/else, while, for, do-while, declarations, assignments.")
    print("==============================================")
    
    while True:
        try:
            s = input('>>> Enter C++ code (type "quit" to exit): \n')
        except EOFError:
            break
        except KeyboardInterrupt:
            print("\nExiting validator.")
            break
        
        if not s or s.lower() == 'quit':
            print("Exiting validator.")
            break
        
        syntax_error_occurred = False 
        
        print("\n--- Validation Result ---")
        
        parser.parse(s)
            
        if not syntax_error_occurred:
             if s.strip():
                 print("✅ Validation SUCCESSFUL: Snippet adheres to the grammar.")
             else:
                 print("Input was empty.")
        else:
             print("🛑 Validation FAILED: Snippet does NOT adhere to the grammar.") 
            
        print("-------------------------\n")