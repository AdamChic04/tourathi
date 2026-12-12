import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/providers/app_provider.dart';

class OrganizerDiscoveryScreen extends StatefulWidget {
  const OrganizerDiscoveryScreen({super.key});
  @override State<OrganizerDiscoveryScreen> createState()=>_OrganizerDiscoveryScreenState();
}
class _OrganizerDiscoveryScreenState extends State<OrganizerDiscoveryScreen>{
  final _db=Supabase.instance.client;
  List<Map<String,dynamic>> _events=[],_requests=[];
  bool _loading=true,_busy=false;
  String? _error;
  String t(String en,String ar)=>context.read<AppProvider>().isArabic?ar:en;
  @override void initState(){super.initState();_load();}
  Future<void> _load()async{
    if(mounted)setState((){_loading=true;_error=null;});
    try{
      final uid=_db.auth.currentUser!.id;
      final events=await _db.from('organizer_events').select().eq('status','published').order('starts_at');
      final bookings=await _db.from('organizer_bookings').select().eq('tourist_id',uid).order('created_at',ascending:false);
      if(mounted)setState((){_events=events;_requests=bookings;});
    }catch(_){if(mounted)setState(()=>_error=t('Could not load trips.','تعذر تحميل الرحلات.'));}
    finally{if(mounted)setState(()=>_loading=false);}
  }
  Future<void> _act(Future<void> Function() action)async{
    if(_busy)return;setState(()=>_busy=true);
    try{await action();await _load();}
    catch(e){if(mounted)ScaffoldMessenger.of(context).showSnackBar(SnackBar(content:Text(e is PostgrestException?e.message:t('Request failed.','تعذر إتمام الطلب.'))));}
    finally{if(mounted)setState(()=>_busy=false);}
  }
  Future<void> _book(Map<String,dynamic> event)async{
    final name=TextEditingController(text:_db.auth.currentUser?.userMetadata?['full_name']?.toString()??'');
    final form=GlobalKey<FormState>();
    final value=await showDialog<String>(context:context,builder:(c)=>AlertDialog(title:Text(t('Request a reservation','طلب حجز')),content:Form(key:form,child:Column(mainAxisSize:MainAxisSize.min,children:[
      Text(t('Your name will be shared with the organizer. This is a request, not a paid ticket.','سيتم مشاركة اسمك مع المنظم. هذا طلب حجز وليس تذكرة مدفوعة.')),
      TextFormField(controller:name,maxLength:120,decoration:InputDecoration(labelText:t('Participant name','اسم المشارك')),validator:(v)=>(v??'').trim().length<2?t('Enter your name','أدخل اسمك'):null),
    ])),actions:[TextButton(onPressed:()=>Navigator.pop(c),child:Text(t('Back','رجوع'))),FilledButton(onPressed:(){if(form.currentState!.validate())Navigator.pop(c,name.text.trim());},child:Text(t('Request','طلب')))]));
    name.dispose();
    if(value==null||!mounted)return;
    await _act(()async{await _db.from('organizer_bookings').insert({'event_id':event['id'],'display_name':value});});
  }
  @override Widget build(BuildContext context){
    context.watch<AppProvider>();
    final upcoming=_events.where((e)=>DateTime.tryParse(e['starts_at'].toString())?.isAfter(DateTime.now())??false);
    return Scaffold(appBar:AppBar(title:Text(t('Organized trips & events','الرحلات والفعاليات المنظمة')),actions:[IconButton(onPressed:_loading?null:_load,icon:const Icon(Icons.refresh))]),body:_loading?const Center(child:CircularProgressIndicator()):_error!=null?Center(child:Text(_error!)):RefreshIndicator(onRefresh:_load,child:ListView(padding:const EdgeInsets.all(16),children:[
      if(_busy)const LinearProgressIndicator(),
      Text(t('Upcoming experiences','التجارب القادمة'),style:Theme.of(context).textTheme.headlineSmall),
      if(upcoming.isEmpty)Padding(padding:const EdgeInsets.all(16),child:Text(t('No published experiences yet.','لا توجد تجارب منشورة بعد.'))),
      for(final e in upcoming)Card(child:Padding(padding:const EdgeInsets.all(14),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
        Text(e['title'].toString(),style:Theme.of(context).textTheme.titleLarge),
        Text("${e['destination']} · ${e['price_jod']} JOD"),
        Text(DateTime.parse(e['starts_at'].toString()).toLocal().toString().substring(0,16)),
        Text(e['description'].toString()),
        if(e['announcement'].toString().isNotEmpty)Text("${t('Update','تحديث')}: ${e['announcement']}"),
        FilledButton(onPressed:_busy||_requests.any((b)=>b['event_id']==e['id'])?null:()=>_book(e),child:Text(t('Request booking','طلب حجز'))),
      ]))),
      const SizedBox(height:20),
      Text(t('My reservations','حجوزاتي'),style:Theme.of(context).textTheme.headlineSmall),
      OutlinedButton.icon(onPressed:()=>context.push('/travel-wallet'),icon:const Icon(Icons.qr_code_2),label:Text(t('Open travel wallet & conversations','افتح محفظة السفر والمحادثات'))),
      for(final b in _requests)Card(child:ListTile(title:Text(_events.where((e)=>e['id']==b['event_id']).map((e)=>e['title'].toString()).firstOrNull??t('Event no longer available','الفعالية غير متاحة')),subtitle:Text(b['status'].toString()),trailing:['pending','confirmed'].contains(b['status'])?TextButton(onPressed:_busy?null:()=>_act(()async{await _db.from('organizer_bookings').update({'status':'cancelled'}).eq('id',b['id']).select().single();}),child:Text(t('Cancel','إلغاء'))):null)),
    ])));
  }
}
