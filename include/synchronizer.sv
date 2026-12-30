
/***************************************************************************
*
* File: synchronizer.sv
*
* Author: Professor Mike Wirthlin
* Class: ECEN 423
*
* Module: synchronizer
*
****************************************************************************/
`timescale 1 ns / 100 ps 

module synchronizer(clk, in, out);

    input wire logic clk, in;
    output logic out;

    // The following always block creates a "synchronizer" for an asynchronous input.
    // A synchronizer synchronizes the asynchronous input to the global clock.
    // This particular synchronizer is just two flip-flops in series.
    // You should always have a synchronizer on
    // any button input if they are used in a sequential circuit.
    //
    // There is no reset: the flip-flops only pass the input through, and they
    // hold the input's value two clock cycles after the clock starts.
    //
    // ASYNC_REG tells the Xilinx tools that these flip-flops synchronize an
    // asynchronous signal: they are placed next to each other (to give the first
    // flip-flop the most time to settle) and are not optimized away.
    (* ASYNC_REG = "TRUE" *) logic [1:0] sync_ff;

    always_ff@(posedge clk)
        sync_ff <= {sync_ff[0], in};

    assign out = sync_ff[1];

endmodule
