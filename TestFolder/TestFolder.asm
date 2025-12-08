
//push constant 3030 -> push 3030 to stack
@3030
D=A
@SP
A=M
M=D
@SP
M=M+1

// pop to pointer 0 i.e changing base address of THIS
@SP
AM=M-1
D=M
@THIS
M=D

//push constant 3040 -> push 3040 to stack
@3040
D=A
@SP
A=M
M=D
@SP
M=M+1

// pop to pointer 1 i.e changing base address of THAT
@SP
AM=M-1
D=M
@THAT
M=D

//push constant 32 -> push 32 to stack
@32
D=A
@SP
A=M
M=D
@SP
M=M+1

// pop to this 2. R14 is a temporary addr to hold "base + i" addr
@2
D=A
@THIS
D=D+M
@R14
M=D
@SP
AM=M-1
D=M
@R14
A=M
M=D

//push constant 46 -> push 46 to stack
@46
D=A
@SP
A=M
M=D
@SP
M=M+1

// pop to that 6. R14 is a temporary addr to hold "base + i" addr
@6
D=A
@THAT
D=D+M
@R14
M=D
@SP
AM=M-1
D=M
@R14
A=M
M=D

//push pointer 0  i.e pushing base addr of THIS to the stack
@THIS
D=M //set "D" = RAM[THIS]
@SP
A=M //goto stack ptr addr
M=D
@SP
M=M+1

//push pointer 1  i.e pushing base addr of THAT to the stack
@THAT
D=M //set "D" = RAM[THAT]
@SP
A=M //goto stack ptr addr
M=D
@SP
M=M+1

// ADD = pop x, pop y, evaluate x+y, push result to stack
//POP
@SP
AM=M-1
D=M
@R5
M=D
//POP
@SP
AM=M-1
D=M
@R6
M=D
@R5  //addition
M=D+M
// PUSH 
@R5
D=M
@SP
A=M
M=D
@SP
M=M+1


// push this 2
@2
D=A
@THIS
A=D+M   //goto addr[THIS(base)+2]
D=M
@SP
A=M
M=D
@SP
M=M+1

// SUB -> pop x, pop y, evaluate x-y, push result to stack
//POP
@SP
AM=M-1
D=M
@R5
M=D
//POP
@SP
AM=M-1
D=M
@R6
M=D
@R5  //subtraction
M=D-M
// PUSH 
@R5
D=M
@SP
A=M
M=D
@SP
M=M+1


// push that 6
@6
D=A
@THAT
A=D+M   //goto addr[THAT(base)+6]
D=M
@SP
A=M
M=D
@SP
M=M+1

// ADD = pop x, pop y, evaluate x+y, push result to stack
//POP
@SP
AM=M-1
D=M
@R5
M=D
//POP
@SP
AM=M-1
D=M
@R6
M=D
@R5  //addition
M=D+M
// PUSH 
@R5
D=M
@SP
A=M
M=D
@SP
M=M+1


//push constant 111 -> push 111 to stack
@111
D=A
@SP
A=M
M=D
@SP
M=M+1

//push constant 333 -> push 333 to stack
@333
D=A
@SP
A=M
M=D
@SP
M=M+1

//push constant 888 -> push 888 to stack
@888
D=A
@SP
A=M
M=D
@SP
M=M+1

// pop to static 8 i.e pop from the stack to StaticTest.8
@SP
AM=M-1
D=M
@StaticTest.8
M=D

// pop to static 3 i.e pop from the stack to StaticTest.3
@SP
AM=M-1
D=M
@StaticTest.3
M=D

// pop to static 1 i.e pop from the stack to StaticTest.1
@SP
AM=M-1
D=M
@StaticTest.1
M=D

// push static 3 i.e push from addr[StaticTest.3] to stack
@StaticTest.3
D=M
@SP
A=M //goto stack ptr addr
M=D
@SP
M=M+1

// push static 1 i.e push from addr[StaticTest.1] to stack
@StaticTest.1
D=M
@SP
A=M //goto stack ptr addr
M=D
@SP
M=M+1

// SUB -> pop x, pop y, evaluate x-y, push result to stack
//POP
@SP
AM=M-1
D=M
@R5
M=D
//POP
@SP
AM=M-1
D=M
@R6
M=D
@R5  //subtraction
M=D-M
// PUSH 
@R5
D=M
@SP
A=M
M=D
@SP
M=M+1


// push static 8 i.e push from addr[StaticTest.8] to stack
@StaticTest.8
D=M
@SP
A=M //goto stack ptr addr
M=D
@SP
M=M+1

// ADD = pop x, pop y, evaluate x+y, push result to stack
//POP
@SP
AM=M-1
D=M
@R5
M=D
//POP
@SP
AM=M-1
D=M
@R6
M=D
@R5  //addition
M=D+M
// PUSH 
@R5
D=M
@SP
A=M
M=D
@SP
M=M+1


// PROGRAM END
(END)
@END
0;JMP
