# -*- coding: utf-8 -*-
"""
Created on Fri Nov  7 13:01:10 2025

@author: tulsi'

"""
import requests #to make github request
from flask import Flask, request, jsonify,render_template

#flask is a tool that lets python code talk to web server
#request is used to get data from user
#json =javascript oject notation
#jsonify is a function of flask that converts python data into json

import requests
import ast #abstract syntax tree
# in python code detect unused variables
#
#measure function length
#catch syntax errors

import re #regular expressions
#pattern matching in text
#To help detect missing semicolons & scan lines


app = Flask(__name__) #it turns our python file into a web server
#We need app = Flask(__name__) to create the web server that allows users to send their code to your analyzer and receive results.


# missing ; semicolon in c++
# Also checks for missing or extra brackets
def validparenthesis(src): #source code

    stack = []
    pairs = {')': '(', '}': '{'}

    for line_num, line in enumerate(src.splitlines(), 1):  # enumerate gives line numbers
        for char in line:
            #push to stack if open 
            if char in "({":
                stack.append((char, line_num))

            #closing bracket check
            elif char in ")}":
                if not stack: #checks if stack empty
                    return f"Line {line_num}: extra closing '{char}' found"  # if stack empty A closing bracket appears without a matching opening one

                last_open, open_line = stack.pop() # last_open = bracket last opened , open_line = line number of bracket that was last opened

                if pairs[char] != last_open:
                    return (
                        f"Line {line_num}: '{char}' does not match '{last_open}' "
                        f"opened at line {open_line}"
                    )

    #if stack not empty after all the transvering , we check which closing is missing
    if stack:
        last_open, open_line = stack[-1]
        if last_open == "(":
            missing = ")"
        else:
            missing = "}"
        return f"Line {open_line}: Missing closing '{missing}'"

    return "Brackets are balanced."



def check_missing_semicolons_cpp(src): #src=source code
    errors = [] #stores mistakes message

    # First checking bracket's correctness
    bracket_check = validparenthesis(src)
    if bracket_check != "Brackets are balanced.":
        errors.append(bracket_check)
    for i, line in enumerate(src.splitlines(), 1): # src.splitlines()=Splits the code into separate lines
        #enumerate gives you both the index and the value when looping
        #i = number line
        #line = text of each line in src

        stripped = line.strip() #removes indentation and excess spacing at the end

        #conditions when not to check
        if not stripped or stripped.startswith("//") or stripped.startswith("#"):
            # #=comment in python and // =comment in c++
            # opening and closing {} dont need semicolon
            continue

        if "for" and "while" in stripped and "(" in stripped:
            #for loop line doesnt need a semicolon at the end
            continue
        
        if not stripped.endswith(";"):#if a line does not end with ; 
            errors.append(f"Line {i}: semicolon missing")

    return errors
            
# python: detect unused and undefined variables
def check_unused_variables_python(src):
    
    try:
        tree = ast.parse(src) # converts the code into an Abstract Syntax Tree
        # This converts the code text into a structured form so the computer can understand its meaning.
        
    except SyntaxError as e:
        
        if "indent" in e.msg.lower():
            return [f"Indentation Error at line {e.lineno}: {e.msg}"]
        # Missing colon after if/for/while/def/class
        keywords = ("if", "elif", "else", "for", "while", "def", "class")
        if any(e.text.strip().startswith(k) for k in keywords) and not e.text.strip().endswith(":"):
            return [f"Syntax Error at line {e.lineno}: Missing ':' at the end of the statement."]

        # Unclosed parentheses or brackets
        if "unexpected eof while parsing" in msg or "was never closed" in msg:
            return [f"Syntax Error at line {e.lineno}: A bracket or parenthesis might be missing or not closed properly."]

        # If Python finds a syntax error while analyzing code, catch the error instead of crashing.
        return [f"SyntaxError: {e.msg} at line {e.lineno}"] # e is the error object

    assigned = set() # variables on the left side of "=" (assigned variables)
    used = set() # variables that are read or accessed later in the code

    class Analyzer(ast.NodeVisitor): # ast.NodeVisitor is a built-in helper class in Python's AST module
        def visit_Assign(self, node): # this function runs every time the analyzer detects a variable assignment
            if isinstance(node.targets[0], ast.Name): # ast.Name represents a simple variable name
                # checks whether the left side of the assignment is a normal variable name
                assigned.add(node.targets[0].id) # .id contains the variable's name as a string
            # we only checked the left side, so we also need to check the right side of the assignment
            self.generic_visit(node) # this instructs the analyzer to continue walking through the node

        def visit_Name(self, node): # this is called whenever a variable name is encountered in the code
            # assignment uses ast.Store, using/accessing uses ast.Load
            if isinstance(node.ctx, ast.Load):
                used.add(node.id)

    Analyzer().visit(tree) # creates an object of the Analyzer class and walks through the entire AST
    # visit(tree) tells the analyzer to scan the entire code structure

    unused = [f"Unused variable: {var}" for var in assigned if var not in used and var not in ("self",)]
    # returns variables that were assigned but never used

    undefined = [f"Variable used before assignment: {var}" for var in used if var not in assigned and var not in ("self",)]
    # returns variables that are used but were never assigned

    return unused + undefined
#same check for cpp 
def check_unused_variables_cpp(src):
    declarations = set()  # variables that are declared
    used = set()          # variables that are referenced

    # List of supported C++ data types
    cpp_types = ["int", "float", "double", "char", "long", "short", "bool", "string"]

    # Convert list into a regular expression
    type_pattern = r'\b(?:' + '|'.join(cpp_types) + r')\s+([a-zA-Z_]\w*)'

    # Find variable declarations
    for match in re.findall(type_pattern, src):
        declarations.add(match)

    # Find variable usage
    for word in re.findall(r'\b[a-zA-Z_]\w*\b', src):
        used.add(word)

    # Variables declared but never used
    unused = declarations - used

    # Variables used but never declared
    undefined = used - declarations

    ignore_list = {
        'return', 'if', 'else', 'for', 'while', 'switch', 'case', 'sizeof',
        'main', 'include', 'cout', 'cin', 'std'
    }
    undefined = [var for var in undefined if var not in ignore_list]

    unused_messages = [f"Unused variable: {var}" for var in unused]
    undefined_messages = [f"Variable used before declaration: {var}" for var in undefined]

    return unused_messages + undefined_messages


def analyze_cpp(src):
    return {
        "missing semilcolons and parenthesis":check_missing_semicolons_cpp(src),
        "variable issues":check_unused_variables_cpp(src)
        }
def analyze_python(src):
    return{
        "variable_issue":check_unused_variables_python(src)
        }
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])#tells flask to create a url endpoint named analyze
#methods=["POST"] means this endpoint accepts data sent from the user
def analyze():
    data = request.get_json()#reads the json data
    lang = data["language"].lower()#as the json contains which language is used 
    src = data["source"]#and the source code

    if lang == "python":
        result = analyze_python(src)
    elif lang in ("cpp", "c++"):
        result = analyze_cpp(src)
    else:
        result = {"error": "Language not supported."}

    return jsonify(result)
@app.route("/github_file", methods=["POST"])#This creates a new API endpoint called /github_file that accepts POST requests.
def github_file():
    
    data = request.get_json()#reads the Json data the user sent
    #extracting the data
    owner = data["owner"]#owner = GitHub user or organization
    repo = data["repo"]#repo = repository name
    path = data["path"]#path = file location inside repo
    ref = data.get("ref", "main")#ref = branch or commit
    #github api url
    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}?ref={ref}"
    headers = {
        "Accept": "application/vnd.github.v3.raw"#sends only the real code no metadata or excess information
        # Add "Authorization": "token YOUR_TOKEN" for private repos or higher rate limits.
    }
    #If file not found, repo missing, or wrong branch → send error response.
    resp = requests.get(api_url, headers=headers)
    if resp.status_code != 200:
        return jsonify({"error": "Unable to fetch file from GitHub.", "details": resp.text}), resp.status_code
    
    file_content = resp.text#raw code form github
    # You can analyze the file or just return it.
    return jsonify({"content": file_content})#returnng the code to the user


if __name__ == "__main__":
    app.run(debug=True)
    #starts the flask web server









