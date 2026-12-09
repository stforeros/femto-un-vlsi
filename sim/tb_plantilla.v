// Plantilla genérica de testbench. Cámbiale el nombre, instancia tu módulo
// y agrega tus propias comprobaciones.
`timescale 1ns/1ps

module tb_plantilla;
    reg clk = 0;
    reg rst_n = 0;

    always #20 clk = ~clk;   // 25 MHz

    // TODO: instanciar el módulo bajo prueba (DUT)
    // mi_modulo dut (.clk(clk), .rst_n(rst_n), ...);

    initial begin
        $dumpfile("tb_plantilla.vcd");
        $dumpvars(0, tb_plantilla);

        #100 rst_n = 1;

        // TODO: estímulos y comprobaciones, por ejemplo:
        // if (dato !== 32'hDEADBEEF) $display("FALLO: %h", dato);
        // else                       $display("OK");

        #10000 $finish;
    end
endmodule
