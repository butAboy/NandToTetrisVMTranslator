""" This is the parser module, it is part of the VM translator package for the vm commands.
    It takes in an input file of the form "file.vm", which contains a VM/intermediate code from the
    compiled high lvl lang, and parses it into a suitable format for the vm translator to procoess."""

import os, re

    
#The constructor -> Takes a ".vm" file path and begins parsing it into a suitable format.

def make_parser(filePath:str):
    """
        Opens the input .vm file and gets ready to parse it.

        Args:
            file_path: The path to the .vm file.
    """
    # check if path doesn't have an extension and add the .vm extention to it
    pattern = re.compile(r"\.[a-zA-Z]+$")
    match = pattern.search(filePath)

    
    if match == None:
        filePath = filePath + ".vm"
    
    if not os.path.exists(filePath):
        if os.path.isabs(filePath):
            raise Exception(f'''file not found: {os.path.basename(filePath)} in {os.path.dirname(filePath)}''')
        else:
            raise Exception(f'''file not found: {os.path.basename(filePath)} in {os.path.dirname(os.path.abspath(filePath))}''')
    elif not filePath.endswith(".vm"):
        raise Exception (f'file not a ".vm" file: {os.path.basename(filePath)}')

    # print(filePath)
    

    # __HELPER FUNCS__
    def cleanLine(text_line):
        #strip whitespaces at the beginning and end of line
        text = text_line.strip()
        
        if text:    #text isn't empty
            if text.startswith('//'): #check if text is a comment
                return ""
            else: #text is an actual command
                # We don't remove in-line spaces, cause commands are of this example format. "pop local 2"
                newtext = text
                #if there's is a comment along the line of the command we remove it bfr passing the command
                if '//' in newtext:
                    newtext = newtext.split('//')[0]
                    return newtext.strip('\n\t ')
                else:
                    return newtext
        else: #text is an empty string
            return text
    

    def get_nextValidCommand() -> str or None:
        """This returns a string of a valid hack command, skips comments and whitespace lines"""
        nonlocal file
        while True:
            line = file.readline()
            if line: #line isn't empty hence not EOF
                cleaned_line = cleanLine(line)
                if cleaned_line:
                    return cleaned_line
               
            else: #line is empty hence EOF
                return ''



    """__STATE VARIABLES__""" 
    #CREATE AND OPEN THE FILE
    file = open(filePath, mode='r')

    #initialize the current line and next line, the current line is initially set to ''
    current_command = ''
    next_command = get_nextValidCommand()

    # create a list holding all the arithmetic-logic commands
    arithmetic_cmds = ['add', 'sub', 'neg', 'eq', 'gt', 'lt', 'and', 'not', 'or']
        


    def hasMoreLines():
        nonlocal next_command
        if next_command !='':
            return True
        else:
            return False

    def advance():
        """ This sets the current command to the next available command if there are any"""
        nonlocal current_command, next_command
        if hasMoreLines():
            current_command = next_command
            next_command = get_nextValidCommand()

    def commandType() -> str:
        nonlocal current_command
        
        if current_command is None or current_command =='':
            raise ValueError("No current command. Call advance() first.")
        
        if current_command.startswith('pop'):
            return "C_POP"
        elif current_command.startswith('push'):
            return "C_PUSH"
        elif current_command.split(' ')[0] in arithmetic_cmds: #aAndL_cmds
            return "C_ARITHMETIC"
        elif current_command.startswith('function'):
            return "C_FUNCTION"
        elif current_command.startswith('goto'):
            return "C_GOTO"
        elif current_command.startswith('if-goto'):
            return "C_IF"
        elif current_command.startswith("call"):
            return "C_CALL"
        elif current_command.startswith('label'):
            return "C_LABEL"
        elif current_command.startswith('return'):
            return "C_RETURN"
        

    
    def arg1() -> str: 
        """
            Returns the first argument of the current command. For example, if current vm command is; 
            "pop argument 4", or say "add"
            then calling arg1() returns the string "argument" or "add".  Do not call if command type is "C_RETURN"
        """
        nonlocal current_command
        cmd_type = commandType()

        if cmd_type == "C_POP" or cmd_type == "C_PUSH":
            return current_command.split(' ')[1]
        elif cmd_type == "C_ARITHMETIC":
            return current_command.split(' ')[0]
        elif cmd_type == "C_RETURN":
            raise ValueError(f"Command type is C_RETURN cannot call arg1().")
        elif cmd_type == "C_FUNCTION":
            return current_command.split(' ')[1]
        elif cmd_type == "C_LABEL":
            return current_command.split(' ')[1]
        elif cmd_type == "C_GOTO":
            return current_command.split(' ')[1]
        elif cmd_type == "C_IF":
            return current_command.split(' ')[1]
        elif cmd_type == "C_CALL":
            return current_command.split(' ')[1]

        # Condtions for rest of command types will follow (i.e C_FUNCTION, C_IF, C_CALL, C_LABEL, C_GOTO)


    def arg2() -> int:
        """
        returns the 2nd argument of the current command. If current command is: "pop local 3", then calling
        arg2() will return 3, or if its "function funcName 5" arg2() will return 5.
        """
        nonlocal current_command
        cmd_type = commandType()

        if cmd_type == "C_POP" or cmd_type == "C_PUSH":
            arg = current_command.split(' ')[2]
            return int(arg)
        elif cmd_type == "C_FUNCTION":
            arg = current_command.split(' ')[2]
            return int(arg)
        elif cmd_type == "C_CALL":
            arg = current_command.split(' ')[2]
            return int(arg)
        else: # any other command type is invalid and calling arg2() raises an error
            raise ValueError(f"arg2() called on incorrect command type: {cmd_type}")



    def close():
        nonlocal file
        try:
            file.close()
            return 'OK'
        except Exception as e:
            return f'Error {e} caused file not to close'


    def message(m):
        if m == "hasMoreLines":
            return hasMoreLines()
        elif m == "advance":
            return advance()
        elif m == "cmdType":
            return commandType()
        elif m == "arg1":
            return arg1()
        elif m == "arg2":
            return arg2()
        elif m == 'close':
            return close()

    
    return message


def arg1(parser):
    return parser("arg1")

def arg2(parser):
    return parser("arg2")

def hasMoreLines(parser):
    return parser("hasMoreLines")

def advance(parser):
    return parser("advance")

def cmd_type(parser):
    return parser("cmdType")

def close(parser):
    return parser('close')




