cd C:/Users/ahmad/AppData/Local/Temp/claude/s/178361782638/scratchpad/qa
s(){ n=$1; i=$2; shift 2; python -X utf8 shot.py base $i shots/geometry2_$n.png "$@" --size 900x600 >/dev/null 2>&1; echo $n $?; }
s zeus jerash-temple-of-zeus "18,1.65,16>9,13,0" "20,17,10>11,15,-2" "24,2,10>15,0,-1" "6,6,8>5,12,-2"
s theodore jerash-church-of-st-theodore "14,3,-46>7,2,-34" "3,1.65,-20>7,1.5,-33" "2,1.65,-24>0,4,-36" "2,1.65,-8>4,6,-13"
s pbyz maan-petra-byzantine-church "14,13,-36>6,9,-25" "3,1.65,-3>4,5.5,-8" "0,1.65,-14>0,2.5,-24" "-14,14,-34>-8,8,-24"
s wing maan-petra-temple-winged-lions "-13,12,18>-7,13,6" "-14,-1,6>-8,-3,1" "3,-2,16>4,9,6" "0,1.65,-2>4,4.5,-6"
s praet mafraq-umm-al-jimal-praetorium "-10,1.65,7>-5,8,-1" "8,1.65,5>10,3,0" "3,1.65,2.5>4,1,-2" "-12,3,-16>-15,7,-6"
s kahf mafraq-dayr-al-kahf-fort "-14,1.65,-18>-18.6,1.2,-23.4" "2,1.65,9>0,4,0" 
s hallabat zarqa-hallabat-mosque "2,1.65,6>1,2.5,-3" "-12,1.65,4>-9,4,-4" "0,1.65,-5>0,2,-14" "-13,7,6>-10,5,0"
s mush amman-qasr-mushatta "2,1.65,8>4,4.5,-1" "0,1.65,-8>5,5,-14" "-5,1.65,-3>-4.2,5.5,-8" "6,8,10>5,9,0"
