""" 
    This is the code writer, it takes an output file (.asm) and writes the corresponding 
    assembly code to it. Takes input from the vm parser that guides the code output.
"""
from pathlib import Path



# Constructor

def writer(filePath : str):

    file_path = Path(filePath)

    file = open(file_path, mode='w')

    # MEMORY SEGMENTS
    virtual_mem = {"argument":"ARG", "local":"LCL", "this":"THIS", "that":"THAT"}

    temp_i = 0      # index for the Temp segment and its memory mapping
    temp_map = ["R5", "R6", "R7", "R8", "R9", "R10", "R11", "R12"]
    
    # the static variable for a given file is of the form "fileName.i; this is applicable to all labels within the file"
    fileName = file_path.with_suffix('').name
    # any label within a function in a file is written as => fileName.funcName$label
    # funcName = 'main'
    funcName = 'bootstrap'

    comparison_count = 0    # Counter for the 'result' and 'true' label of the comparison operator
    return_count = 0    #counter for no. of return statements in a function.



    # ____HELPER FUNCTIONS____
    def pop():
        # might modify this to take arguments instead, (of the form segment, indx)
        nonlocal temp_map, temp_i
 
        # pop_code = f'@SP\nM=M-1\nA=M\nD=M\@{temp_map[temp_i]}\nM=D\n'
        pop_code = f'@SP\nAM=M-1\nD=M\n@{temp_map[temp_i]}\nM=D\n'  
        temp_i += 1
        
        return f'//POP\n' + pop_code
    
    def push(temp_indx):
        # if temp_i ==0:
        #     push_code = f'@{temp_map[0]}\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
        #     return f'// push \n' + push_code
        # else:
        #     push_code = f'@{temp_map[temp_i-1]}\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
        #     return f'// push \n' + push_code
        push_code = f'@{temp_map[temp_indx]}\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
        return f'// PUSH \n' + push_code

    def setFileName(name:str):
        # function is called by the VM_translator.py module; it sets the name for label symbols in particular file
        # file_path = Path(filePath)
        nonlocal fileName 
        fileName = name

    
    def setFuncName(function:str):
        # this helps the code_writer know that we're inside a function {for generating labels.}. Is called by the VM_translator 
        # whenever we enter a new function.
        nonlocal funcName, return_count
        funcName = function
        # anytime we enter a new function we set return count to 0
        return_count = 0
        
    
    


    # **********************YOU MIGHT HAVE TO CHANGE THE PUSH COMMAND 'CUS OF THE ARITHMETIC ADD & SUB ***********************
    def writeArithmetic(command): 
        comment = ''
        code = ""
        nonlocal file, temp_i, temp_map, comparison_count

        if command == "add":    #addition command that performs "x + y", implemented as pop ope1, pop ope2, evaluate, push res.
            # the temp segment indx, holds the index(es) of the temp segments used
            reg_indx = []

            operandX = pop()
            reg_indx.append(temp_i-1)
            operandY = pop()
            reg_indx.append(temp_i-1)

            # addition = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nD=D+M\n@{temp_map[reg_indx[1]]}\nD=M'
            # addition = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nM=D+M\n'
            addition = f'//add\n@{temp_map[reg_indx[0]]}\nM=D+M\n'
            result = push(0)

            comment = f'// ADD = pop x, pop y, evaluate x+y, push result to stack'
            code = operandX + operandY + addition + result
            #set temp_i back to 0 when we're done
            temp_i = 0 
        
        elif command == "sub":# x-y, results in popping y first from the stack then x
            reg_indx = []

            operandX = pop()
            reg_indx.append(temp_i-1)

            operandY = pop()
            reg_indx.append(temp_i-1)

            # subtraction = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nM=D-M\n'
            subtraction = f'//subtract\n@{temp_map[reg_indx[0]]}\nM=D-M\n'
            result = push(0)

            comment = f'// SUB -> pop x, pop y, evaluate x-y, push result to stack'
            code = operandX + operandY + subtraction + result

            #set temp_i back to 0 when we're done
            temp_i = 0 
        
        elif command == 'neg':

            operand = pop()
            negation = f'@{temp_map[0]}\nM=-M\n'
            result = push(0)

            comment = f'// NEG -> pop x, evaluate -x, push result to stack'
            code = operand + negation + result
            #set temp_i back to 0 
            temp_i = 0

        # ____COMPARISON => EQ, GT, & LT____ 
        # Equals to
        elif command == "eq": # x==y, results in popping y first from the stack then x
            reg_indx = []

            operandX = pop()
            reg_indx.append(temp_i-1)
            
            operandY = pop()
            reg_indx.append(temp_i-1)
            # if an issues arises add file and func name to true and result labels to make them more unique.
            true = f'TRUE_{comparison_count}'
            result = f'RESULT_{comparison_count}'
            # D=-1, -1 is returns 1111111111111111 in two's compliment which we chose to rep true
            equalsTo = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nD=D-M\n@{true}\nD;JEQ\nD=0\n@{result}\n0;JMP\n({true})\nD=-1\n({result})\n@{temp_map[reg_indx[1]]}\nM=D\n'
            
            comment = f'// EQ -> pop x, pop y, evaluate x==y, push result'
            code = operandX + operandY + equalsTo + push(1)
            #set temp_i back to 0 and increment comparison_count
            temp_i = 0
            comparison_count +=1

        # Greater than
        elif command == "gt": # x>y, results in popping y first from the stack then x
            reg_indx = []

            operandX = pop()
            reg_indx.append(temp_i-1)
            
            operandY = pop()
            reg_indx.append(temp_i-1)
            
            true = f'TRUE_{comparison_count}'
            result = f'RESULT_{comparison_count}'
            # D=-1, -1 rpresents 1111111111111111 in two's compliment which we chose to rep true
            greater_than = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nD=D-M\n@{true}\nD;JGT\nD=0\n@{result}\n0;JMP\n({true})\nD=-1\n({result})\n@{temp_map[reg_indx[1]]}\nM=D'
            
            comment = f'// GT -> pop x, pop y, evaluate x>y, push result'
            code = operandX + operandY + greater_than + push(1)
            #set temp_i back to 0 and increment comparison_count
            temp_i = 0
            comparison_count +=1


        elif command == "lt": # x<y, results in popping y first from the stack then x
            reg_indx = []

            operandX = pop()
            reg_indx.append(temp_i-1)
            
            operandY = pop()
            reg_indx.append(temp_i-1)
            
            true = f'TRUE_{comparison_count}'
            result = f'RESULT_{comparison_count}'

            # D=-1, -1 is returns 1111111111111111 in two's compliment which we chose to rep true
            less_than = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nD=D-M\n@{true}\nD;JLT\nD=0\n@{result}\n0;JMP\n({true})\nD=-1\n({result})\n@{temp_map[reg_indx[1]]}\nM=D\n'
            
            comment = f'// LT -> pop x, pop y, evaluate x<y, push result'
            code = operandX + operandY + less_than + push(1)
            #set temp_i back to 0 
            temp_i = 0
            comparison_count +=1

        elif command == "and":  # x and y, results in popping y first from the stack then x
            reg_indx = []

            operandX = pop()
            reg_indx.append(temp_i-1)
            
            operandY = pop()
            reg_indx.append(temp_i-1)
           
            # and_logic = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nD=D&M\n@{temp_map[reg_indx[1]]}\nM=D'
            and_logic = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nM=D&M'


            comment = f'// AND -> pop x, pop y, evaluate x AND y, push result'
            code = operandX + operandY + and_logic + push(0)
            #set temp_i back to 0 and increment comparison_count
            temp_i = 0
            


        elif command == "or":  # x or y, results in popping y first from the stack then x
            reg_indx = []

            operandX = pop()
            reg_indx.append(temp_i-1)
            
            operandY = pop()
            reg_indx.append(temp_i-1)
            
            # or_logic = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nD=D|M\n@{temp_map[reg_indx[1]]}\nM=D'
            or_logic = f'@{temp_map[reg_indx[1]]}\nD=M\n@{temp_map[reg_indx[0]]}\nM=D|M'

            comment = f'// OR -> pop x, pop y, evaluate x OR y, push result'
            code = operandX + operandY + or_logic + push(0)
            #set temp_i back to 0 
            temp_i = 0

        elif command == "not":  # not x, results in popping x first from the stack then evaluate NOT
            reg_indx = []

            operandX = pop()
            reg_indx.append(temp_i-1)
            
            not_logic = f'@{temp_map[reg_indx[0]]}\nM=!M\n'

            comment = f'// NOT -> pop x, evaluate NOT x, push result'
            code = operandX + not_logic + push(0)
            #set temp_i back to 0 
            temp_i = 0

        file.write('\n' + comment + '\n')
        file.write(code + "\n")



    def writePushPop(command, segment, index):
        comment = ''
        code = ''
        nonlocal file, fileName, virtual_mem

        # _________PUSH________
        if command == "C_PUSH":     # write code for pushing to stack
            # do sth
            if segment == "pointer":
                if index == 0:
                    comment = comment + f'//push {segment} {index}  i.e pushing base addr of THIS to the stack'
                    code = code + f'@THIS\nD=M //set "D" = RAM[THIS]\n@SP\nA=M //goto stack ptr addr\nM=D\n@SP\nM=M+1'
                elif index == 1: 
                    comment = comment + f'//push {segment} {index}  i.e pushing base addr of THAT to the stack'
                    code = code + f'@THAT\nD=M //set "D" = RAM[THAT]\n@SP\nA=M //goto stack ptr addr\nM=D\n@SP\nM=M+1'
            
            elif segment == "constant":
                comment = comment + f'//push {segment} {index} -> push {index} to stack'
                code = code + f'@{index}\nD=A\n@SP\nA=M\nM=D\n@SP\nM=M+1'
                

            elif segment == "static":
                variable_name = fileName + f'.{index}'
                comment = comment + f'// push {segment} {index} i.e push from addr[{variable_name}] to stack'
                code = code + f'@{variable_name}\nD=M\n@SP\nA=M //goto stack ptr addr\nM=D\n@SP\nM=M+1'
                
            elif segment == "temp":
                comment = f'// push {segment} {index}'
                code = f'@{temp_map[index]}\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1'
                
            elif segment in virtual_mem.keys():
                comment = comment + f'// push {segment} {index}'
                if index == 0:
                    code = code + f'@{virtual_mem[segment]}\nA=M   //goto addr[{virtual_mem[segment]}(base)+{index}]\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1'
                else:
                    # code = code + f'@{index}\nD=A\n@{virtual_mem[segment]}\nD=D+M\nA=D //goto addr[{virtual_mem[segment]}(base)+{index}]\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1'
                    code = code + f'@{index}\nD=A\n@{virtual_mem[segment]}\nA=D+M   //goto addr[{virtual_mem[segment]}(base)+{index}]\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1'

                

        # _________POP________
        elif command == "C_POP":    # write code for popping from stack
        
            if segment == "pointer":    # If segment is pointer, then it means we want to change base addr of THIS or THAT
                if index == 0:  # THIS
                    comment = comment + f'// pop to {segment} {index} i.e changing base address of THIS'
                    code = code + f'@SP\nAM=M-1\nD=M\n@THIS\nM=D'
                elif index ==1: # THAT
                    comment = comment + f'// pop to {segment} {index} i.e changing base address of THAT'
                    code = code + f'@SP\nAM=M-1\nD=M\n@THAT\nM=D'

            elif segment == "static":
                variable_name = fileName + f'.{index}'
                comment = comment + f'// pop to {segment} {index} i.e pop from the stack to {variable_name}'
                code = code + f'@SP\nAM=M-1\nD=M\n@{variable_name}\nM=D'
                
            elif segment == "temp":   #segment is temp
                comment = comment + f'// pop to {segment} {index}. R14 is a temporary addr to hold "base + i" addr'
                # NB - by setting A to M-1 after calling SP, you automatically move the stack pointer one register up
                code = code + f'@SP\nAM=M-1\nD=M\n@{temp_map[index]}\nM=D'   

            elif segment in virtual_mem.keys() :
                # register R14 is used to temporarily store the segment's "base + i" address
                comment = comment + f'// pop to {segment} {index}. R14 is a temporary addr to hold "base + i" addr'
                code = code + f"@{index}\nD=A\n@{virtual_mem[segment]}\nD=D+M\n@R14\nM=D\n@SP\nAM=M-1\nD=M\n@R14\nA=M\nM=D"
                
                    
        
        file.write('\n' + comment + '\n')
        file.write(code + "\n")

    
    def writeLabel(labelName:str):
        nonlocal funcName, fileName
        # we use the standard (fileName.funcName$labelName) to give a unique name to each label generated.
        comment = f'//Label'
        if '.' in funcName:
            code = f'({funcName}${labelName})'
        else:
            code = f'({fileName}.{funcName}${labelName})'

        file.write( comment + '\n')
        file.write(code + '\n')

    
    def writeGoto(labelName):
        # generates the assembly equivalent  of the "goto labelName" vm command
        # An implementation idea was to use a dict to store all generated labels, with their labelName key. But remember different functions
        # may have the same labelName but different generated assembly labels. Thus causing keys to collide.
        comment ='//GOTO label -> unconditional jump'
        code = ''
        nonlocal funcName, fileName
        if '.' in funcName:
            label = f'{funcName}${labelName}'
        else:
            label = f'{fileName}.{funcName}${labelName}'
        code = f'@{label}\n0;JMP'

        file.write( comment + '\n')
        file.write(code + '\n')


    def writeIf(labelName:str):
        # pop conditon value from stack and then check if its true jump to labelName instruction address 
        nonlocal funcName,fileName,temp_map
        if '.' in funcName:
            label = f'{funcName}${labelName}'
        else:
            label = f'{fileName}.{funcName}${labelName}'
        comment =f'//IF-GOTO label -> if condition true, jump to {label}'
        code = f'@SP\nAM=M-1\nD=M\n@{label}\nD;JNE'
        
        file.write( comment + '\n')
        file.write(code + '\n')

 
    def writeFunction(name:str, nVars:int):     # vm code function declaration is of the form 'function f nVars'
        # every function in every file is written as such in assembly, fileName.funcName
        nonlocal fileName, funcName
        # generate function label
        if '.' in name:
            funcLabel = f'{name}'
        else:
            funcLabel = f'{fileName}.{name}'
        """to initialze the local variable, we either write a loop pushing 0 nVars times to stack or we just offset SP by nVars"""
        # push_vars = f'// Initialize loop counter\n@{nVars}//init loop counter\nD=A\n@R13 // Use R13 as temp reg for loop counter\nM=D\n// (loop_start)
        # \n({name}.LOOP_START)\n@R13\nD=M\n@{name}.LOOP_END\nD;JEQ // If R13 is 0, jump to LOOP_END\n// Push 0\n@SP\nA=M\nM=0\n@SP\nM=M+1
        # \n// Decrement counter\n@R13\nM=M-1\n@{name}.LOOP_START\n0;JMP\n// (loop_end)\n({name}.LOOP_END)'

        init_localVars = f'//initialize local vars\n@{nVars}\nD=A\n@SP\nM=D+M\n' #offset stack pointer by nVars

        file.write(f'//declare function => function {funcLabel} {nVars} local vars\n')
        file.write(f'({funcLabel})\n')
        # initialize nVars local variables
        file.write(init_localVars) 

    
    def writeCall(name:str, nArgs):    # vm code function call is of the form 'call f nArgs'
        """ This takes a name param for the function and an int "nArgs" indicating the no. of args
            that is passed to the function. Note that bfr writeCall is called the caller function must have
            already pushed the necessary arguments onto the stack.
        """
        # call function funcName with nArgs passed. NB -> Calling a function in the VM code always happens like this; PUSH nArgs
        # SAVE caller's state, repositon ARG and LCL then GOTO functionName label
        nonlocal fileName, funcName, return_count    # NB-> funcName = name of caller, while name = name of called function

        if '.' in name:  #external files compulsorily calls a function with its namespace i.e "call anotherFile.funcName i"
            calledFuncLabel = f'{name}'
            # print(name)
        else: # this else block is helpful if a class or file attempts to call a function defined in itself. 
            calledFuncLabel = f'{fileName}.{name}' 
        #generate return address (fileName.funcName$ret.i). 'i' is the nth return label within the function
        return_addr = f'{fileName}.{funcName}$ret.{return_count}'
        # push return address and frame of the caller to stack.
        pushRetAddr = f'//save return address and caller\'s frame\n@{return_addr}\nD=A\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
        pushLCL = f'@LCL\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
        pushARG = f'@ARG\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n' # NB- Here we're pushing the address of the caller's ARG onto the stack
        pushTHIS = f'@THIS\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
        pushTHAT = f'@THAT\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n'
        # reposition ARG & LCL
        reposARG = f'@SP\nD=M\n@5\nD=D-A\n@{nArgs}\nD=D-A\n@ARG\nM=D\n'
        reposLCL = f'@SP\nD=M\n@LCL\nM=D\n'
        # write goto functionName i.e call the function
        goto = f'//goto function execution\n@{calledFuncLabel}\n0;JMP\n'

        code= pushRetAddr + pushLCL + pushARG + pushTHIS + pushTHAT + reposARG + reposLCL + goto + f'({return_addr})'
        comment = f'//call function -> call {calledFuncLabel} {nArgs} args'

        return_count +=1

        file.write(comment + '\n')
        file.write(code + '\n')


    def writeReturn():
        """ This activates the calling function's frame, and sets the returned value in the stack address that comes immediately
            after the calling function's working stack.
        """
        # store LCL in a temporary address NB the base adddress of LCL happens to be the address on the stack that comes immediately after
        # the callers saved frame.
        frame = f'@LCL  //save LCL to temporary address\nD=M\n@R13\nM=D\n'
        # get return address of the caller and store in a temp variable e.g @R14
        retAddr = f'//get return address\n@5\nA=D-A\nD=M\n@R14\nM=D\n'
        # send returned value up to caller's working stack
        retValue = f'//send return val to caller\'s wrkin stack\n@SP\nAM=M-1\nD=M\n@ARG\nA=M\nM=D\n'
        # reposition the stack pointer (the address that comes after ARG 0)
        reposSP = f'//reposition SP\n@ARG\nD=M+1\n@SP\nM=D\n'
        # restoreTHAT = f'@R13\nD=M\n@1\nA=D-A\nD=M\n@THAT\nM=D'
        restoreTHAT = f'@R13 //restore caller\'s "THAT"\nA=M-1\nD=M\n@THAT\nM=D\n'
        restoreTHIS = f'@R13 //restore caller\'s "THIS"\nD=M\n@2\nA=D-A\nD=M\n@THIS\nM=D\n'
        restoreARG = f'@R13 //restore caller\'s "ARG"\nD=M\n@3\nA=D-A\nD=M\n@ARG\nM=D\n'
        restoreLCL = f'@R13 //restore caller\'s "LCL"\nD=M\n@4\nA=D-A\nD=M\n@LCL\nM=D\n'
        gotoReturn = f'@R14 //goto caller\'s return\nA=M\n0;JMP'  #return execution back to the point where function was called from

        comment = f'//Return process'
        code = frame + retAddr + retValue + reposSP + restoreTHAT + restoreTHIS + restoreARG + restoreLCL + gotoReturn
        file.write(comment + '\n')
        file.write(code + '\n')





    def terminate():
        comment = f'// PROGRAM END'
        code = f'(END)\n@END\n0;JMP'

        
        file.write('\n' + comment + '\n')
        file.write(code + "\n")
    
    

    def close():
        nonlocal file
        try:
            file.close()
            return 'OK'
        except Exception as e:
            return f'Error {e} caused file not to close'

    def message(m):
        if m == "writePP":
            return writePushPop
        elif m == 'writeArith':
            return writeArithmetic
        elif m == "close":
            return close()
        elif m == 'terminate':
            return terminate()
        elif m == "setFileName":
            return setFileName
        elif m == "setName":
            return setFuncName
        elif m == 'label':
            return writeLabel
        elif m == 'goto':
            return writeGoto
        elif m == 'if':
            return writeIf
        elif m == 'function':
            return writeFunction
        elif m == 'call':
            return writeCall
        elif m == 'return':
            return writeReturn()

        
    # Bootstrap code
    # bootstrap = f'@SP\n@256\nD=A\n@SP\nM=D\n//Call Sys.init\n@Sys.init\n0;JMP\n'
    # file.write('//BOOTSTRAP\n' + bootstrap)
    file.write(f'//BOOTSTRAP - Set SP\n@SP\n@256\nD=A\n@SP\nM=D\n')
    writeCall('Sys.init', 0)
    file.write(f'//COMMENT: after bootstraping, the starting stack becomes RAM[262]\n')
    print(fileName)


    return message


""" Construcutor opens the file and waits then in the VM_Tranlator sript, while vm_parser object still has more lines, we 
    can call the various write methods. When this is done and we break out of the loop we close the output file by calling
    the close method.
"""

def writePushPop(writer, command, segment, index):
    return writer('writePP')(command, segment, index)

def writeArithmetic(writer, command):
    return writer('writeArith')(command)

def close(writer):
    return writer('close')

def terminate(writer):
    return writer('terminate')

def setFileName(writer, fileName):
    return writer('setFileName')(fileName)

def setFuncName(writer, funcName):
    return writer('setName')(funcName)

def writeLabel(writer, label):
    return writer('label')(label)

def writeGoto(writer, labelName):
    return writer('goto')(labelName)

def writeIf(writer, labelName):
    return writer('if')(labelName)

def writeFunction(writer, funcName, n):
    return writer('function')(funcName, n)

def writeCall(writer, funcName, n):
    return writer('call')(funcName, n)

def writeReturn(writer):
    return writer('return')
    
    
            
    
        
