Q=C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/qa
cd C:/Users/ahmad/StudioProjects/tourathi/tools/ar
for i in madaba-mount-nebo-basilica madaba-machaerus-royal-courtyard madaba-umm-ar-rasas-st-stephen karak-castle-reception-hall tafilah-khirbet-edh-dharih-temple tafilah-khirbet-et-tannur-temple aqaba-wadi-ramm-temple-of-allat aqaba-mamluk-castle; do
echo "== $i"; python -X utf8 build_${i//-/_}.py 2>&1 | tail -2; python -X utf8 catalogue.py $i --check 2>&1 | tail -1
(cd $Q/tools; python -X utf8 check_one.py $i | head -4)
[ $i = tafilah-khirbet-et-tannur-temple ] || timeout 100 python -X utf8 simulation_match.py $Q/match/south_x.json --poses $Q/../sm/poses --pictures $Q/match/lit_new $i 2>&1 | tail -1
done
