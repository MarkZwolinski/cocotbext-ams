* instrument: saturation limit (V).  Steps the DC source inst_src from inst_from towards inst_to by inst_step
* (> 0), with an operating point at each step, and reports the last source value at which every device in
* inst_devs is saturated (|vds| > |vdsat|), interpolated: e.g. one end of the input common-mode range of a
* follower.  Runs its own operating points, so it needs no analysis before it; it puts the source back to
* inst_from and leaves the current plot as it found it.
* Each op makes a new current plot, and vectors live in a plot, so the loop's state is kept in variables.
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
set instr_plot = $curplot
let instr_n = floor(abs($inst_to - $inst_from)/$inst_step) + 2
set instr_n = "$&instr_n"
set instr_dir = 1
if $inst_to lt $inst_from
  set instr_dir = -1
end
set instr_x = $inst_from
set instr_xp = $inst_from
set instr_mp = 0
set instr_v = 1e99
set instr_first = 1
set instr_done = 0
repeat $instr_n
  if $instr_done eq 0
    alter $inst_src dc = $instr_x
    op
    * the smallest saturation margin over the devices (a device that cannot be read gives -1)
    let instr_m = 1e99
    foreach instr_d $inst_devs
      let instr_md = -1
      let instr_md = abs(@{$instr_d}[vds]) - abs(@{$instr_d}[vdsat])
      if instr_md lt instr_m
        let instr_m = instr_md
      end
    end
    let instr_xv = $instr_x
    if instr_m le 0
      if $instr_first eq 1
        echo INSTR_NOTE $inst_name not saturated at the start of the sweep
      else
        let instr_vv = $instr_xp + (instr_xv - $instr_xp)*$instr_mp/($instr_mp - instr_m)
        set instr_v = "$&instr_vv"
      end
      set instr_done = 1
    else
      set instr_xp = "$&instr_xv"
      set instr_mp = "$&instr_m"
      set instr_first = 0
      if $instr_dir*($instr_x - $inst_to) ge 0
        set instr_v = $instr_x
        echo INSTR_NOTE $inst_name saturated over the whole sweep: its end reported
        set instr_done = 1
      end
      let instr_nx = instr_xv + $instr_dir*$inst_step
      if $instr_dir*(instr_nx - $inst_to) gt 0
        let instr_nx = $inst_to
      end
      set instr_x = "$&instr_nx"
    end
    destroy $curplot
  end
end
alter $inst_src dc = $inst_from
setplot $instr_plot
if $instr_v lt 1e98
  echo INSTR $inst_name $instr_v V
else
  echo INSTR $inst_name nan V
end
.endc
