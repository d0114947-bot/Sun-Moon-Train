cd /tmp/claude-0/-home-claude/abce22cd-6235-5141-b5ff-f91aa22653ed/scratchpad
for t in tisl tfar tnb tact5 tcollect tarc ttasks tsv tend tlate2 ttrs3d tchaps tguide tscape tcomp tseedq tglow theroes tsi3d trr3d tbc tdf tchap tdeep tinfo tlate twild tdyn_df tdyn_si tdyn_rr tdyn_bc tdyn_trs tdyn_sv tpro te1 tact2 tact3 tfb tfb2 tfb3 tdecide tfb5; do echo "== $t"; timeout 1200 python3 $t.py > rls_$t.txt 2>&1; tail -1 rls_$t.txt; grep -E "FAIL|Error" rls_$t.txt|head -4; done
echo REGDONE
