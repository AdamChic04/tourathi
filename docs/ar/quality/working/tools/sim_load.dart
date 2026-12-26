// What ar_simulation.dart page() and simulation_view_io.dart do with the model, timed on this computer.
import 'dart:convert';import 'dart:io';
void main(List<String> a){final q=a[0];
 for(final id in ['jerash-nymphaeum','ajloun-castle','amman-roman-theatre-stage']){
  final model=File('$q/base/assets/ar/$id/model.glb').readAsBytesSync(),photo=File('$q/base/assets/ar_demo/$id.webp').readAsBytesSync(),page=File('$q/base/assets/ar_demo/page.html').readAsStringSync();
  for(var r=0;r<3;r++){final s=Stopwatch()..start();
   final d=jsonEncode({'name':'مبنى','photo':'data:image/webp;base64,${base64Encode(photo)}','model':base64Encode(model)});final t1=s.elapsedMilliseconds;
   final h=page.replaceFirst('/*DEMO*/null',d.replaceAll('</',r'<\/'));final t2=s.elapsedMilliseconds;
   final u=utf8.encode(h);final t3=s.elapsedMilliseconds;
   if(r==2)print('$id model ${model.length} html chars ${h.length} utf8 ${u.length} | encode $t1 ms, replace ${t2-t1} ms, utf8 ${t3-t2} ms, total $t3 ms, peak rss ${ProcessInfo.maxRss>>20} MB');}}}
