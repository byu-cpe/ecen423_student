# branch_test.s: all six branches (taken and not taken, signed and
# unsigned), jal and jalr. s1 counts the branches that went the right way;
# a wrong decision skips an addi or runs a bad one.
.text
    li   s1, 0
    li   t0, -1                 # 0xffffffff: -1 signed, largest unsigned
    li   t1, 1
    beq  t0, t0, ok1
    addi s1, s1, -100
ok1:  addi s1, s1, 1
    beq  t0, t1, bad
    bne  t0, t1, ok2
    addi s1, s1, -100
ok2:  addi s1, s1, 1
    bne  t1, t1, bad
    blt  t0, t1, ok3             # -1 < 1 signed
    addi s1, s1, -100
ok3:  addi s1, s1, 1
    blt  t1, t0, bad
    bge  t1, t0, ok4
    addi s1, s1, -100
ok4:  addi s1, s1, 1
    bge  t0, t1, bad
    bltu t1, t0, ok5             # 1 < 0xffffffff unsigned
    addi s1, s1, -100
ok5:  addi s1, s1, 1
    bltu t0, t1, bad
    bgeu t0, t1, ok6
    addi s1, s1, -100
ok6:  addi s1, s1, 1
    bgeu t1, t0, bad
    bge  t1, t1, ok7             # equal counts as >=
    addi s1, s1, -100
ok7:  addi s1, s1, 1
    jal  ra, func               # call, then return with jalr
    addi s1, s1, 1
    la   t2, func2
    jalr ra, 0(t2)
    addi s1, s1, 1
    li   a7, 10
    ecall
func:
    addi s1, s1, 10
    jalr zero, 0(ra)
func2:
    addi s1, s1, 20
    ret
bad:
    li   s1, -1
    li   a7, 10
    ecall
