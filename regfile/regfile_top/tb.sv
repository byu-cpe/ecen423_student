`timescale 1ns / 1ps
/***************************************************************************
*
* Module: tb (testbench for datapath.sv; provided: do not edit)
*
* Class: ECEN 423
*
* Description:
*   Tests your datapath module directly (not through regfile_top, so there
*   are no buttons). It executes instructions the way regfile_top does: one
*   cycle with write = 0 (the register file reads), then one cycle with
*   write = 1 (the ALU result is checked and written). It keeps its own copy
*   of the 32 registers and checks every result against it:
*     1. every register reads 0 at the start;
*     2. addi from x0 loads a value into every register (x0 must stay 0);
*     3. 400 instructions: every R-type and I-type operation, with random
*        registers, values and immediates, including writes to x0;
*     4. every register is read back at the end.
*   The sequence is the same on every run.
*
****************************************************************************/

module tb ();

    localparam logic [3:0] ALU_AND = 4'b0000;
    localparam logic [3:0] ALU_OR  = 4'b0001;
    localparam logic [3:0] ALU_ADD = 4'b0010;
    localparam logic [3:0] ALU_SUB = 4'b0110;
    localparam logic [3:0] ALU_LT  = 4'b0111;
    localparam logic [3:0] ALU_LTU = 4'b1011;
    localparam logic [3:0] ALU_SRL = 4'b1000;
    localparam logic [3:0] ALU_SLL = 4'b1001;
    localparam logic [3:0] ALU_SRA = 4'b1010;
    localparam logic [3:0] ALU_XOR = 4'b1101;
    localparam logic [3:0] OPS[10] = '{ALU_AND, ALU_OR, ALU_ADD, ALU_SUB, ALU_LT, ALU_LTU,
                                      ALU_SRL, ALU_SLL, ALU_SRA, ALU_XOR};

    logic clk = 0;
    logic [4:0] readReg1 = 0, readReg2 = 0, writeReg = 0;
    logic write = 0, alu_src = 0;
    logic [3:0] alu_op = ALU_ADD;
    logic [31:0] immediate = 0;
    logic [31:0] result;

    logic [31:0] regs [32];     // the testbench's copy of the registers
    int errors = 0;
    int checks = 0;
    logic [31:0] rand_state = 32'h2545F491;

    always #5 clk = ~clk;      // 100 MHz

    datapath dut (.clk(clk), .readReg1(readReg1), .readReg2(readReg2), .writeReg(writeReg),
        .write(write), .alu_op(alu_op), .alu_src(alu_src), .immediate(immediate), .result(result));

    // Fixed pseudo-random sequence (xorshift), the same on every run
    function automatic logic [31:0] next_rand();
        rand_state ^= rand_state << 13;
        rand_state ^= rand_state >> 17;
        rand_state ^= rand_state << 5;
        return rand_state;
    endfunction

    function automatic logic [31:0] alu_model(input logic [3:0] op, input logic [31:0] a, input logic [31:0] b);
        case (op)
            ALU_AND: return a & b;
            ALU_OR:  return a | b;
            ALU_ADD: return a + b;
            ALU_SUB: return a - b;
            ALU_LT:  return {31'b0, $signed(a) < $signed(b)};
            ALU_LTU: return {31'b0, a < b};
            ALU_SRL: return a >> b[4:0];
            ALU_SLL: return a << b[4:0];
            ALU_SRA: return $unsigned($signed(a) >>> b[4:0]);
            ALU_XOR: return a ^ b;
            default: return a + b;
        endcase
    endfunction

    function automatic string op_name(input logic [3:0] op, input logic imm);
        string n;
        case (op)
            ALU_AND: n = "and";  ALU_OR:  n = "or";   ALU_ADD: n = "add";
            ALU_SUB: n = "sub";  ALU_LT:  n = "slt";  ALU_SRL: n = "srl";
            ALU_SLL: n = "sll";  ALU_SRA: n = "sra";  ALU_XOR: n = "xor";
            ALU_LTU: n = "sltu";
            default: n = "???";
        endcase
        if (imm && op == ALU_LTU) return "sltiu";
        return imm ? {n, "i"} : n;
    endfunction

    // Execute one instruction: a READ cycle, then a WRITE cycle (write = 1).
    // If do_write is 0, the WRITE cycle keeps write = 0 (as when regfile_top
    // reads a register for the display).
    task automatic execute(input logic [3:0] op, input logic [4:0] rd, input logic [4:0] rs1,
                           input logic [4:0] rs2, input logic use_imm, input logic [31:0] imm,
                           input logic do_write = 1);
        logic [31:0] expected;
        string text;
        // READ cycle
        @(negedge clk);
        readReg1 = rs1; readReg2 = rs2; writeReg = rd;
        alu_op = op; alu_src = use_imm; immediate = imm; write = 0;
        // WRITE cycle
        @(negedge clk);
        write = do_write;
        expected = alu_model(op, regs[rs1], use_imm ? imm : regs[rs2]);
        #1;
        checks++;
        if (use_imm)
            text = $sformatf("%s x%0d, x%0d, %0d", op_name(op, 1), rd, rs1, $signed(imm));
        else
            text = $sformatf("%s x%0d, x%0d, x%0d", op_name(op, 0), rd, rs1, rs2);
        if (result !== expected) begin
            errors++;
            if (errors <= 10)
                $display("[%0t ns] ERROR: %s (x%0d = 32'h%h%s): result is 32'h%h, expected 32'h%h",
                    $time, text, rs1, regs[rs1],
                    use_imm ? "" : $sformatf(", x%0d = 32'h%h", rs2, regs[rs2]), result, expected);
        end
        if (do_write && rd != 0)
            regs[rd] = expected;
    endtask

    // Read register r through the datapath (addi x0, xr, 0 with no write)
    task automatic check_register(input logic [4:0] r);
        execute(ALU_ADD, 5'd0, r, 5'd0, 1'b1, 32'h0, 1'b0);
    endtask

    // A sign-extended 12-bit immediate
    function automatic logic [31:0] imm12(input logic [31:0] r);
        return {{20{r[11]}}, r[11:0]};
    endfunction

    initial begin
        logic [31:0] r;
        logic [3:0] op;
        logic use_imm;
        logic [31:0] imm;

        for (int i = 0; i < 32; i++)
            regs[i] = 32'h0;
        $display("===== Datapath testbench =====");
        repeat (2) @(negedge clk);

        $display("[%0t ns] 1. Every register reads 0 at the start", $time);
        for (int i = 0; i < 32; i++)
            check_register(i[4:0]);

        $display("[%0t ns] 2. addi from x0 into every register (and into x0)", $time);
        for (int i = 0; i < 32; i++)
            execute(ALU_ADD, i[4:0], 5'd0, 5'd0, 1'b1, imm12(next_rand()));
        for (int i = 0; i < 32; i++)
            check_register(i[4:0]);

        $display("[%0t ns] 3. 400 R-type and I-type instructions", $time);
        for (int n = 0; n < 400; n++) begin
            r = next_rand();
            op = OPS[r[3:0] % 10];
            use_imm = r[4] && op != ALU_SUB;     // there is no subi
            imm = imm12(next_rand());
            // Shift immediates are 5 bits (srai also sets bit 10)
            if (use_imm && (op == ALU_SLL || op == ALU_SRL))
                imm = {27'b0, imm[4:0]};
            if (use_imm && op == ALU_SRA)
                imm = {21'b0, 1'b1, 5'b0, imm[4:0]};
            r = next_rand();
            // About one in sixteen instructions writes x0
            execute(op, (r[3:0] == 0) ? 5'd0 : r[8:4], r[13:9], r[18:14], use_imm, imm);
            if (n % 50 == 49)
                check_register(r[23:19]);
        end

        $display("[%0t ns] 4. Every register at the end", $time);
        for (int i = 0; i < 32; i++)
            check_register(i[4:0]);

        $display("[%0t ns] %0d results checked, %0d errors", $time, checks, errors);
        if (errors == 0)
            $display("===== TEST PASSED =====");
        else
            $display("===== TEST FAILED =====");
        $finish;
    end

endmodule
