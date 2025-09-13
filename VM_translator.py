""" This is the VM translator it makes use of the services of vm_parser.py and code_writer.py
    It generates an equivalent binary code in a '.asm' file of the intermediate code passed
    in a .vm file, and stores it in the same directory as the vm file.
"""

import vm_parser, code_writer
from pathlib import Path


#__STAGE 1__ Receive file and pass it to the parser.


#Inintialize '.vm' file path
print('''Please input the absolute path to file if the file isn\'t in the current directory
Hint: use / delimitter when writing path directory or \\\\ to avoid errors ''')

# Strip extra double quotes incase text input was pasted and not typed
path = input('\'.vm\' path path here: ')
path = path.strip('"')


# check if path is a folder or file. If file generate corresponding single ".asm" file, else if folder, get all ".vm" files in folder and
# generate single corresponding ".asm" file comprising of all the codes for each ".vm" file in the folder.

pathObj = Path(path)




def fileTranslate(file):
    # initialize the vm parser
    parser = vm_parser.make_parser(file) 

    #__STAGE 2__ Using the parser and code-writer, translate the vm code to hack assembly
    output_file = file.split('.')[0] + '.asm'
    # intialize code writer
    writer = code_writer.writer(output_file)


    # parsing and writing
    # print(vm_parser.hasMoreLines(parser))
    while vm_parser.hasMoreLines(parser):
        vm_parser.advance(parser)
        if vm_parser.cmd_type(parser) == "C_PUSH":
            # get memory segment and index
            segment = vm_parser.arg1(parser)
            index = vm_parser.arg2(parser)
            # write corresponding hack assembly code
            code_writer.writePushPop(writer, "C_PUSH", segment, index)
    
        elif vm_parser.cmd_type(parser) == "C_POP":
            # get memory segment and index
            segment = vm_parser.arg1(parser)
            index = vm_parser.arg2(parser)
            # write corresponding hack assembly code
            code_writer.writePushPop(writer, "C_POP", segment, index)
    
        elif vm_parser.cmd_type(parser) == "C_ARITHMETIC":
            # get type of command: add, sub, neg, eq, gt, lt, and, or, not
            command = vm_parser.arg1(parser)
            # write corresponding hack assembly code
            code_writer.writeArithmetic(writer, command)

        elif vm_parser.cmd_type(parser) == "C_LABEL":
            # get label name
            label = vm_parser.arg1(parser)
            # write corresponding hack assembly code
            code_writer.writeLabel(writer, label)
            
        elif vm_parser.cmd_type(parser) == "C_GOTO":
            # get label name
            label = vm_parser.arg1(parser)
            # write corresponding hack assembly code
            code_writer.writeGoto(writer, label)

        elif vm_parser.cmd_type(parser) == "C_IF":
            # get label name
            label = vm_parser.arg1(parser)
            # write corresponding hack assembly code
            code_writer.writeIf(writer, label)
        
        elif vm_parser.cmd_type(parser) == "C_FUNCTION":
            # get function name and no. of local variable
            name = vm_parser.arg1(parser)
            variables = vm_parser.arg2(parser)
            # write corresponding hack assembly code
            code_writer.setFuncName(writer, name)
            code_writer.writeFunction(writer, name, variables)
            
        elif vm_parser.cmd_type(parser) == "C_CALL":
            # get function name and no. of args passed
            name = vm_parser.arg1(parser)
            args = vm_parser.arg2(parser)
            # write the corresponding assembly code
            code_writer.writeCall(writer, name, args)

        elif vm_parser.cmd_type(parser) == "C_RETURN":
                
            # write the corresponding assembly code
            code_writer.writeReturn(writer)

    # once we're done write the terminating line for the assembly code and close output file
    code_writer.terminate(writer)
    code_writer.close(writer)

    # close parser
    vm_parser.close(parser)

    print(f".\n.\n.\n.\nTranslation complete. Assembly code saved to:\n{output_file}")


def folderTranslate(folder):
    extension = ".vm"
    vm_files = list(folder.glob(f"*{extension}"))

    output_file = str(folder.joinpath(folder.name +'.asm'))
    # intialize code writer
    writer = code_writer.writer(output_file)

    for file in vm_files:

        pathString = file.with_suffix('').name
        # create the parser for file and start writing to output file
        parser = vm_parser.make_parser(str(file))
        # set fileName for the code writer 
        code_writer.setFileName(writer, pathString)

        while vm_parser.hasMoreLines(parser):
            vm_parser.advance(parser)
            if vm_parser.cmd_type(parser) == "C_PUSH":
                # get memory segment and index
                segment = vm_parser.arg1(parser)
                index = vm_parser.arg2(parser)
                # write corresponding hack assembly code
                code_writer.writePushPop(writer, "C_PUSH", segment, index)

            elif vm_parser.cmd_type(parser) == "C_POP":
                # get memory segment and index
                segment = vm_parser.arg1(parser)
                index = vm_parser.arg2(parser)
                # write corresponding hack assembly code
                code_writer.writePushPop(writer, "C_POP", segment, index)
    
            elif vm_parser.cmd_type(parser) == "C_ARITHMETIC":
                # get type of command: add, sub, neg, eq, gt, lt, and, or, not
                command = vm_parser.arg1(parser)
                # write corresponding hack assembly code
                code_writer.writeArithmetic(writer, command)
            
            elif vm_parser.cmd_type(parser) == "C_LABEL":
                # get label name
                label = vm_parser.arg1(parser)
                # write corresponding hack assembly code
                code_writer.writeLabel(writer, label)
            
            elif vm_parser.cmd_type(parser) == "C_GOTO":
                # get label name
                label = vm_parser.arg1(parser)
                # write corresponding hack assembly code
                code_writer.writeGoto(writer, label)

            elif vm_parser.cmd_type(parser) == "C_IF":
                # get label name
                label = vm_parser.arg1(parser)
                # write corresponding hack assembly code
                code_writer.writeIf(writer, label)
            
            elif vm_parser.cmd_type(parser) == "C_FUNCTION":
                # get function name and no. of local variable
                name = vm_parser.arg1(parser)
                variables = vm_parser.arg2(parser)
                # write corresponding hack assembly code
                code_writer.setFuncName(writer, name)
                code_writer.writeFunction(writer, name, variables)
            
            elif vm_parser.cmd_type(parser) == "C_CALL":
                # get function name and no. of args passed
                name = vm_parser.arg1(parser)
                args = vm_parser.arg2(parser)
                # write the corresponding assembly code
                code_writer.writeCall(writer, name, args)

            elif vm_parser.cmd_type(parser) == "C_RETURN":
                
                # write the corresponding assembly code
                code_writer.writeReturn(writer)

        vm_parser.close(parser)

    # once we're done write the terminating line for the assembly code and close output file
    code_writer.terminate(writer)
    code_writer.close(writer)
    print(f".\n.\n.\n.\nTranslation complete. Assembly code saved to: \n{output_file}")
            





if pathObj.is_file():
    fileTranslate(str(pathObj))
else:
    folderTranslate(pathObj)