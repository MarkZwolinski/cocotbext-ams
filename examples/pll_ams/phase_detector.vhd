-- VHDL translation of phase_detector.sv (Mark Zwolinski, 24/07/08): asynchronous phase detector.
-- present_state follows next_state after 1 ns (the SystemVerilog "assign #1ns"). As a VHDL enumeration,
-- present_state starts at its leftmost value, A, so no power-on state is needed (unlike Icarus's X).
library ieee;
use ieee.std_logic_1164.all;

entity phase_detector is
  port (inA, inB : in  std_logic;
        qA, qB   : out std_logic);
end entity phase_detector;

architecture asynchronous of phase_detector is
  type state_type is (A, B, C, D, E, F, G, H);
  signal present_state, next_state : state_type;
begin

  com : process (present_state, inA, inB)
  begin
    next_state <= present_state;
    qA <= '1';
    qB <= '1';
    case present_state is
      when A =>
        if inA = '0' and inB = '1' then
          next_state <= E;
        elsif inA = '1' and inB = '0' then
          next_state <= B;
        end if;
      when B =>
        qA <= '0';
        if inA = '0' and inB = '1' then
          next_state <= D;
        elsif inA = '1' and inB = '1' then
          next_state <= C;
        end if;
      when C =>
        if inA = '0' and inB = '1' then
          next_state <= D;
        elsif inA = '1' and inB = '0' then
          next_state <= F;
        end if;
      when D =>
        if inA = '0' and inB = '0' then
          next_state <= A;
        elsif inA = '1' and inB = '1' then
          next_state <= H;
        end if;
      when E =>
        qB <= '0';
        if inA = '1' and inB = '1' then
          next_state <= C;
        elsif inA = '1' and inB = '0' then
          next_state <= F;
        end if;
      when F =>
        if inA = '0' and inB = '0' then
          next_state <= A;
        elsif inA = '1' and inB = '1' then
          next_state <= G;
        end if;
      when G =>
        qB <= '0';
        if inA = '0' and inB = '0' then
          next_state <= E;
        elsif inA = '0' and inB = '1' then
          next_state <= D;
        end if;
      when H =>
        qA <= '0';
        if inA = '0' and inB = '0' then
          next_state <= B;
        elsif inA = '1' and inB = '0' then
          next_state <= F;
        end if;
    end case;
  end process com;

  present_state <= next_state after 1 ns;

end architecture asynchronous;
