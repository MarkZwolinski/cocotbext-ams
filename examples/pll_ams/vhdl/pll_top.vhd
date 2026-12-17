-- The digital side of the PLL (pll.va in Zwolinski 2009; see ../README.md) in VHDL: reference clock (100 kHz), phase detector P0, counter
-- C0. The analogue part (L0, L1, V0) is the stub pll_analog, simulated in ngspice by cocotbext-ams.
library ieee;
use ieee.std_logic_1164.all;

entity pll_top is
end entity pll_top;

architecture structure of pll_top is
  signal up_d, down_d, VCO_out, VCO_div : std_logic;
  signal ref_clk : std_logic := '0';
begin

  ref_clk <= not ref_clk after 5000 ns;

  P0 : entity work.phase_detector
    port map (inA => ref_clk, inB => VCO_div, qA => up_d, qB => down_d);
  A0 : entity work.pll_analog
    port map (up_d => up_d, down_d => down_d, vco_out => VCO_out);
  C0 : entity work.counter
    generic map (N => 5)
    port map (clk => VCO_out, count => VCO_div);

end architecture structure;
