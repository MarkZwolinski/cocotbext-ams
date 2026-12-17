-- Black-box stub for the PLL's analogue part (VHDL). The bridge drives up_d and down_d into SPICE as
-- 0/5 V and writes vco_out from the VCO output (threshold 2.5 V) at each sync point. vco_out has no driver
-- here, so the written value holds.
library ieee;
use ieee.std_logic_1164.all;

entity pll_analog is
  port (up_d, down_d : in  std_logic;
        vco_out      : out std_logic := '0');
end entity pll_analog;

architecture stub of pll_analog is
begin
end architecture stub;
