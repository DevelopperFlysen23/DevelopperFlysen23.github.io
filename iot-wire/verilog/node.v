// node.v - Clocked device node for the iot-wire simulator.
//
// Models a single wired node (MCU, sensor, relay, LED or motor) with a
// packet input register and a packet output register, both updated on the
// rising edge of clk. A valid frame on pkt_in is acknowledged by raising
// ack for one cycle and latched into rx_data. When tx_en is asserted the
// contents of tx_data are presented on pkt_out.

`timescale 1ns / 1ps

module node (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        pkt_in_valid,
    input  wire [31:0] pkt_in,
    output reg         ack,
    input  wire        tx_en,
    input  wire [31:0] tx_data,
    output reg         pkt_out_valid,
    output reg  [31:0] pkt_out
);

    reg [31:0] rx_data;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            ack            <= 1'b0;
            rx_data        <= 32'd0;
            pkt_out_valid  <= 1'b0;
            pkt_out        <= 32'd0;
        end else begin
            // Latch an incoming frame and acknowledge for one cycle.
            if (pkt_in_valid) begin
                rx_data <= pkt_in;
                ack     <= 1'b1;
            end else begin
                ack <= 1'b0;
            end

            // Drive the output register when a transmit is requested.
            if (tx_en) begin
                pkt_out       <= tx_data;
                pkt_out_valid <= 1'b1;
            end else begin
                pkt_out_valid <= 1'b0;
            end
        end
    end

endmodule
