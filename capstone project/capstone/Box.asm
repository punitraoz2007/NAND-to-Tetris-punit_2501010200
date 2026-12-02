// Box.asm  -  K = 0
// Black box while any key is pressed, white when released.
// Starts at row 0, 20 rows tall, 16 pixels wide (1 word(s)) from the left edge.
// First word of row 0 = SCREEN + 32*0 = 16384

(MAIN)
    @KBD
    D=M
    @BLACK
    D;JNE           // key pressed -> black
    @color
    M=0             // no key -> white
    @DRAW
    0;JMP
(BLACK)
    @color
    M=-1
(DRAW)
    @16384
    D=A
    @addr
    M=D             // addr = first word of the box
    @20
    D=A
    @rows
    M=D             // rows = 20
(ROWLOOP)
    @1
    D=A
    @cols
    M=D             // cols = 1
(COLLOOP)
    @color
    D=M
    @addr
    A=M
    M=D             // RAM[addr] = color
    @addr
    M=M+1
    @cols
    MD=M-1
    @COLLOOP
    D;JGT
    @31
    D=A
    @addr
    M=D+M           // jump to the start of the next screen row (32 - 1)
    @rows
    MD=M-1
    @ROWLOOP
    D;JGT
    @MAIN
    0;JMP
