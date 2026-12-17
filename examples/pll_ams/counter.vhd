-- VHDL translation of counter.sv (Mark Zwolinski, 17/09/07): count is 1 for one clock in every N+1.
-- cnt starts at 0 (the SystemVerilog "integer cnt = 0"); count has no initial value ('U', like reg's X).
library ieee;
use ieee.std_logic_1164.all;

entity counter is
  generic (N : natural := 4);
  port (count : out std_logic;
        clk   : in  std_logic);
end entity counter;

architecture behavioural of counter is
  signal cnt : natural := 0;
begin

  process (clk)
  begin
    if rising_edge(clk) then
      cnt <= cnt + 1;
      if cnt = N then
        cnt <= 0;
        count <= '1';
      else
        count <= '0';
      end if;
    end if;
  end process;

end architecture behavioural;
