# slice plates one at a time with Bambu Studio: 5_slice.sh <X2D|P1S> [plates]  (cwd = work folder, 3mf in out/)
pr=$1; shift; for n in ${@:-1 2 3 4 5 6 7 8 9}; do d=sl/${pr}_$n; for a in 1 2 3; do rm -rf $d; mkdir -p $d; timeout 1500 "/c/Program Files/Bambu Studio/bambu-studio.exe" --slice $n --debug 2 --outputdir "$(cygpath -m $PWD/$d)" "$(cygpath -m $PWD/out/ChubbyBeagleCandleHolder_V3_$pr.3mf)" > $d/log.txt 2>&1; [ -f $d/result.json ] && break; echo "$pr $n try $a: no result"; done
python -I -c "
import json,sys;r=json.load(open(sys.argv[1]+'/result.json',encoding='utf-8'));s=(r.get('sliced_plates') or [{}])[0]
print(sys.argv[1],'code',r['return_code'],r['error_string'],'| h',round(s.get('total_predication',0)/3600,1),'| g',[round(f['total_used_g']) for f in s.get('filaments',[])],'| warn:',s.get('warning_message'))" $d; done
