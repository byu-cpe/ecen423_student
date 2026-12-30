`timescale 1ns / 1ps
/***************************************************************************
*
* Module: decoder (provided: do not edit)
*
* Class: ECEN 423
*
* Description:
*   Instruction decoder for the single-step processor (regfile_top). It takes
*   a 32-bit RISC-V instruction apart into the signals your datapath needs:
*   the register numbers, the ALU operation, the ALU's second operand
*   (register or immediate) and the sign-extended immediate. You will build
*   a decoder like this one for your processor in a later lab.
*
*   Supported instructions (supported = 1):
*     R-type (opcode 0110011): add sub and or xor sll srl sra slt sltu
*     I-type (opcode 0010011): addi andi ori xori slti sltiu slli srli srai
*   Every other instruction gives supported = 0.
*
*   The ALU operation codes are the ones from the ALU lab.
*
****************************************************************************/

module decoder (
    input wire logic [31:0] instruction,
    output logic [4:0] readReg1,        // rs1
    output logic [4:0] readReg2,        // rs2 (R-type)
    output logic [4:0] writeReg,        // rd
    output logic [3:0] alu_op,
    output logic alu_src,               // 0 = readData2 (R-type), 1 = immediate (I-type)
    output logic [31:0] immediate,      // I-type immediate, sign-extended
    output logic supported              // 1 if the instruction is supported
);

    // Opcodes
    localparam logic [6:0] OPCODE_OP     = 7'b0110011;   // R-type
    localparam logic [6:0] OPCODE_OP_IMM = 7'b0010011;   // I-type ALU

    // ALU operation codes (from the ALU lab)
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

    // funct7 values
    localparam logic [6:0] FUNCT7_0   = 7'b0000000;
    localparam logic [6:0] FUNCT7_ALT = 7'b0100000;   // sub, sra, srai

    logic [6:0] opcode, funct7;
    logic [2:0] funct3;

    // Instruction fields
    assign opcode = instruction[6:0];
    assign funct3 = instruction[14:12];
    assign funct7 = instruction[31:25];
    assign writeReg = instruction[11:7];
    assign readReg1 = instruction[19:15];
    assign readReg2 = instruction[24:20];
    assign immediate = {{20{instruction[31]}}, instruction[31:20]};

    always_comb begin
        alu_op = ALU_ADD;
        alu_src = 1'b0;
        supported = 1'b0;
        case (opcode)
            OPCODE_OP: begin
                alu_src = 1'b0;
                case (funct3)
                    3'b000: if (funct7 == FUNCT7_0) begin alu_op = ALU_ADD; supported = 1'b1; end
                            else if (funct7 == FUNCT7_ALT) begin alu_op = ALU_SUB; supported = 1'b1; end
                    3'b001: if (funct7 == FUNCT7_0) begin alu_op = ALU_SLL; supported = 1'b1; end
                    3'b010: if (funct7 == FUNCT7_0) begin alu_op = ALU_LT; supported = 1'b1; end
                    3'b011: if (funct7 == FUNCT7_0) begin alu_op = ALU_LTU; supported = 1'b1; end
                    3'b100: if (funct7 == FUNCT7_0) begin alu_op = ALU_XOR; supported = 1'b1; end
                    3'b101: if (funct7 == FUNCT7_0) begin alu_op = ALU_SRL; supported = 1'b1; end
                            else if (funct7 == FUNCT7_ALT) begin alu_op = ALU_SRA; supported = 1'b1; end
                    3'b110: if (funct7 == FUNCT7_0) begin alu_op = ALU_OR; supported = 1'b1; end
                    3'b111: if (funct7 == FUNCT7_0) begin alu_op = ALU_AND; supported = 1'b1; end
                    default: ;
                endcase
            end
            OPCODE_OP_IMM: begin
                alu_src = 1'b1;
                case (funct3)
                    3'b000: begin alu_op = ALU_ADD; supported = 1'b1; end   // addi
                    3'b001: if (funct7 == FUNCT7_0) begin alu_op = ALU_SLL; supported = 1'b1; end   // slli
                    3'b010: begin alu_op = ALU_LT; supported = 1'b1; end    // slti
                    3'b011: begin alu_op = ALU_LTU; supported = 1'b1; end   // sltiu
                    3'b100: begin alu_op = ALU_XOR; supported = 1'b1; end   // xori
                    3'b101: if (funct7 == FUNCT7_0) begin alu_op = ALU_SRL; supported = 1'b1; end   // srli
                            else if (funct7 == FUNCT7_ALT) begin alu_op = ALU_SRA; supported = 1'b1; end   // srai
                    3'b110: begin alu_op = ALU_OR; supported = 1'b1; end    // ori
                    3'b111: begin alu_op = ALU_AND; supported = 1'b1; end   // andi
                    default: ;
                endcase
            end
            default: ;
        endcase
    end

endmodule
