`timescale 1ns / 1ps
/***************************************************************************
*
* Module: regfile_top (provided: do not edit)
*
* Class: ECEN 423
*
* Description:
*   A single-step processor for the Register File lab. It runs a short
*   program of R-type and I-type ALU instructions, one instruction for each
*   press of btnc, on your datapath (datapath.sv: your register file and
*   your ALU). This module provides everything else: the instruction memory,
*   the instruction decoder (decoder.sv), the step sequencer, the buttons,
*   the seven-segment display and the LEDs.
*
*   Supported instructions:
*     R-type: add sub and or xor sll srl sra slt sltu
*     I-type: addi andi ori xori slti sltiu slli srli srai
*
*   User interface:
*     btnu  Reset: go back to the first instruction and set a0 (x10) to the
*           switches, sign-extended to 32 bits. The other registers keep
*           their values (they start at 0 when the board is configured).
*     btnc  Step: execute the next instruction.
*     btnl  Show the previous register on the display.
*     btnr  Show the next register on the display.
*     btnd  While held, show the upper 16 bits of the displayed register
*           (the decimal points light) instead of the lower 16 bits.
*     sw    The program's input, copied into a0 at reset.
*
*     Seven-segment display: the displayed register, in hex. After each
*       step, the display shows the register the instruction wrote (rd).
*     led[4:0]   number of the displayed register
*     led[13:8]  number of the next instruction to execute (0-32)
*     led[14]    error: the next instruction is not supported (the program stops)
*     led[15]    done: the program has ended (an all-zero word, or 32 instructions)
*
*   Each instruction takes two clock cycles, because the register file's reads
*   are registered:
*     READ:  the register numbers go to the register file, which reads them
*            at the end of the cycle;
*     WRITE: the ALU result is ready, and `write` is 1 so the register file
*            writes it to rd at the end of the cycle.
*   Between steps, the display reads the displayed register through the
*   datapath: it presents `addi x0, xN, 0` (N = the displayed register) with
*   `write` = 0, so the ALU result is the value of xN.
*
* Parameters:
*   DEBOUNCE_CYCLES: debounce time of the buttons, in clock cycles.
*   PROGRAM_FILE:    the program (hex, one instruction per line). The Makefile
*                    assembles program.s into work/program_text.mem.
*
****************************************************************************/

module regfile_top #(
    parameter int DEBOUNCE_CYCLES = 500_000,
    parameter string PROGRAM_FILE = "program_text.mem"
) (
    input wire logic clk,
    input wire logic btnc,              // step
    input wire logic btnu,              // reset
    input wire logic btnl,              // previous register
    input wire logic btnr,              // next register
    input wire logic btnd,              // show the upper 16 bits
    input wire logic [15:0] sw,         // the program's input (a0)
    output logic [15:0] led,
    output logic [6:0] seg,
    output logic [3:0] an,
    output logic dp
);

    localparam int IMEM_WORDS = 32;
    localparam logic [4:0] INPUT_REG = 5'd10;   // a0
    localparam logic [3:0] ALUOP_ADD = 4'b0010;

    ///////////////////////////////////////////////////////////////
    // Buttons and switches
    ///////////////////////////////////////////////////////////////
    logic rst, btnd_sync;
    logic btnc_sync, btnc_debounced, step;
    logic btnl_sync, btnl_debounced, show_prev;
    logic btnr_sync, btnr_debounced, show_next;
    logic [15:0] sw_reg;

    // Reset (btnu) and btnd are levels: they only need a synchronizer
    synchronizer sync_u (.clk(clk), .in(btnu), .out(rst));
    synchronizer sync_d (.clk(clk), .in(btnd), .out(btnd_sync));

    // btnc, btnl and btnr act once per press: synchronizer -> debouncer -> one shot
    synchronizer sync_c (.clk(clk), .in(btnc), .out(btnc_sync));
    debouncer #(.DEBOUNCE_CYCLES(DEBOUNCE_CYCLES)) deb_c (.clk(clk), .rst(rst), .in(btnc_sync), .out(btnc_debounced));
    oneshot os_c (.clk(clk), .rst(rst), .in(btnc_debounced), .os(step));

    synchronizer sync_l (.clk(clk), .in(btnl), .out(btnl_sync));
    debouncer #(.DEBOUNCE_CYCLES(DEBOUNCE_CYCLES)) deb_l (.clk(clk), .rst(rst), .in(btnl_sync), .out(btnl_debounced));
    oneshot os_l (.clk(clk), .rst(rst), .in(btnl_debounced), .os(show_prev));

    synchronizer sync_r (.clk(clk), .in(btnr), .out(btnr_sync));
    debouncer #(.DEBOUNCE_CYCLES(DEBOUNCE_CYCLES)) deb_r (.clk(clk), .rst(rst), .in(btnr_sync), .out(btnr_debounced));
    oneshot os_r (.clk(clk), .rst(rst), .in(btnr_debounced), .os(show_next));

    // The switches are registered before they are used
    always_ff @(posedge clk)
        sw_reg <= sw;

    ///////////////////////////////////////////////////////////////
    // Instruction memory: 32 words, loaded with the program. Words after
    // the end of the program are 0, which ends the program.
    ///////////////////////////////////////////////////////////////
    logic [31:0] imem [0:IMEM_WORDS-1];
    initial begin
        for (int i = 0; i < IMEM_WORDS; i++)
            imem[i] = 32'h0;
        $readmemh(PROGRAM_FILE, imem);
    end

    ///////////////////////////////////////////////////////////////
    // Step sequencer
    ///////////////////////////////////////////////////////////////
    typedef enum logic [1:0] {IDLE, READ, WRITE} state_t;
    state_t state = READ;               // at configuration, start by loading a0
    logic load_input = 1'b1;            // the current step loads a0 from the switches
    logic [5:0] pc = '0;                // number of the next instruction (0-32)
    logic [4:0] show_reg = INPUT_REG;   // the displayed register

    logic [31:0] instruction;
    logic done, error;

    // The next instruction (also the one being executed during READ and WRITE)
    assign instruction = (pc < IMEM_WORDS) ? imem[pc[4:0]] : 32'h0;

    // Decoded fields of the instruction
    logic [4:0] dec_readReg1, dec_readReg2, dec_writeReg;
    logic [3:0] dec_alu_op;
    logic dec_alu_src, dec_supported;
    logic [31:0] dec_immediate;

    decoder decoder_i (.instruction(instruction), .readReg1(dec_readReg1), .readReg2(dec_readReg2),
        .writeReg(dec_writeReg), .alu_op(dec_alu_op), .alu_src(dec_alu_src),
        .immediate(dec_immediate), .supported(dec_supported));

    assign done = (instruction == 32'h0);
    assign error = !done && !dec_supported;

    always_ff @(posedge clk) begin
        if (rst) begin
            // Load a0 from the switches when reset is released
            state <= READ;
            load_input <= 1'b1;
            pc <= '0;
            show_reg <= INPUT_REG;
        end else begin
            case (state)
                IDLE: begin
                    if (step && !done && !error) begin
                        state <= READ;
                        load_input <= 1'b0;
                    end else if (show_prev)
                        show_reg <= show_reg - 1;
                    else if (show_next)
                        show_reg <= show_reg + 1;
                end
                READ:
                    state <= WRITE;
                WRITE: begin
                    state <= IDLE;
                    if (load_input)
                        show_reg <= INPUT_REG;
                    else begin
                        pc <= pc + 1;
                        show_reg <= dec_writeReg;   // show the result of the instruction
                    end
                    load_input <= 1'b0;
                end
                default:
                    state <= IDLE;
            endcase
        end
    end

    ///////////////////////////////////////////////////////////////
    // Datapath (your register file and ALU)
    ///////////////////////////////////////////////////////////////
    logic [4:0] dp_readReg1, dp_readReg2, dp_writeReg;
    logic [3:0] dp_alu_op;
    logic dp_alu_src, dp_write;
    logic [31:0] dp_immediate, dp_result;

    always_comb begin
        if (state == IDLE) begin
            // Read the displayed register: addi x0, xN, 0 with no write
            dp_readReg1 = show_reg;
            dp_readReg2 = 5'd0;
            dp_writeReg = 5'd0;
            dp_alu_op = ALUOP_ADD;
            dp_alu_src = 1'b1;
            dp_immediate = 32'h0;
        end else if (load_input) begin
            // addi a0, x0, <switches>
            dp_readReg1 = 5'd0;
            dp_readReg2 = 5'd0;
            dp_writeReg = INPUT_REG;
            dp_alu_op = ALUOP_ADD;
            dp_alu_src = 1'b1;
            dp_immediate = {{16{sw_reg[15]}}, sw_reg};
        end else begin
            // The program's instruction
            dp_readReg1 = dec_readReg1;
            dp_readReg2 = dec_readReg2;
            dp_writeReg = dec_writeReg;
            dp_alu_op = dec_alu_op;
            dp_alu_src = dec_alu_src;
            dp_immediate = dec_immediate;
        end
    end
    assign dp_write = (state == WRITE);

    datapath datapath_i (.clk(clk), .readReg1(dp_readReg1), .readReg2(dp_readReg2),
        .writeReg(dp_writeReg), .write(dp_write), .alu_op(dp_alu_op), .alu_src(dp_alu_src),
        .immediate(dp_immediate), .result(dp_result));

    ///////////////////////////////////////////////////////////////
    // Display and LEDs
    ///////////////////////////////////////////////////////////////
    logic [31:0] shown = '0;   // value of the displayed register

    // Between steps the datapath's result is the displayed register
    always_ff @(posedge clk)
        if (state == IDLE)
            shown <= dp_result;

    sevensegmentcontrol4 display (.clk(clk), .dataIn(btnd_sync ? shown[31:16] : shown[15:0]),
        .digitDisplay(4'b1111), .digitPoint(btnd_sync ? 4'b1111 : 4'b0000),
        .anode(an), .segment(seg), .dp(dp));

    assign led[4:0] = show_reg;
    assign led[7:5] = 3'b000;
    assign led[13:8] = pc;
    assign led[14] = error;
    assign led[15] = done;

endmodule
