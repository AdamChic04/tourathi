import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/providers/app_provider.dart';
import 'marketplace_workspace.dart';

class OrganizerPortal extends StatefulWidget {
  const OrganizerPortal({super.key});
  @override State<OrganizerPortal> createState()=>_OrganizerPortalState();
}
class _OrganizerPortalState extends State<OrganizerPortal>{
  final _db=Supabase.instance.client;
  List<Map<String,dynamic>> _events=[],_bookings=[];
  bool _loading=true,_working=false;
  String? _error;
  int _tab=0;
  bool get ar=>context.read<AppProvider>().isArabic;
  String t(String en,String arabic)=>ar?arabic:en;
  @override void initState(){super.initState();_load();}
  Future<void> _load() async {
    if(mounted)setState((){_loading=true;_error=null;});
    try{
      final user=_db.auth.currentUser;
      if(user==null)throw StateError('Sign in required');
      final events=await _db.from('organizer_events').select().eq('organizer_id',user.id).order('starts_at');
      final ids=events.map((e)=>e['id'] as String).toList();
      final bookings=ids.isEmpty?<Map<String,dynamic>>[]:await _db.from('organizer_bookings').select().inFilter('event_id',ids).order('created_at',ascending:false);
      if(mounted)setState((){_events=events;_bookings=bookings;});
    }catch(_){if(mounted)setState(()=>_error=t('Unable to load workspace.','تعذر تحميل مساحة العمل.'));}
    finally{if(mounted)setState(()=>_loading=false);}
  }
  Future<void> _write(Future<void> Function() action)async{
    if(_working)return;
    setState(()=>_working=true);
    try{await action();await _load();}
    catch(e){if(mounted)ScaffoldMessenger.of(context).showSnackBar(SnackBar(content:Text(e is PostgrestException?e.message:t('Could not save changes.','تعذر حفظ التغييرات.'))));}
    finally{if(mounted)setState(()=>_working=false);}
  }
  Future<void> _edit([Map<String,dynamic>? event, String initialKind='trip'])async{
    final result=await showDialog<Map<String,dynamic>>(context:context,builder:(_)=>_EventEditor(event:event,arabic:ar,initialKind:initialKind));
    if(result==null||!mounted)return;
    await _write(()async{
      if(event==null){await _db.from('organizer_events').insert(result);}
      else{await _db.from('organizer_events').update(result).eq('id',event['id']).select().single();}
    });
  }
  Future<void> _status(Map<String,dynamic> event,String status)async{
    final ok=await showDialog<bool>(context:context,builder:(c)=>AlertDialog(title:Text(status=='cancelled'?t('Cancel this event?','إلغاء الفعالية؟'):t('Publish this event?','نشر الفعالية؟')),content:Text(status=='cancelled'?t('Existing booking records will be retained.','سيتم الاحتفاظ بسجلات الحجوزات.'):t('Tourists will be able to request reservations.','يمكن للسياح طلب الحجوزات.')),actions:[TextButton(onPressed:()=>Navigator.pop(c,false),child:Text(t('Back','رجوع'))),FilledButton(onPressed:()=>Navigator.pop(c,true),child:Text(t('Confirm','تأكيد')))]));
    if(ok==true&&mounted)await _write(()async{await _db.from('organizer_events').update({'status':status}).eq('id',event['id']).select().single();});
  }
  String _title(dynamic id)=>_events.where((e)=>e['id']==id).map((e)=>e['title'] as String).firstOrNull??'Event';
  String _date(dynamic date)=>DateTime.tryParse(date.toString())?.toLocal().toString().substring(0,16)??'';
  @override Widget build(BuildContext context){
    context.watch<AppProvider>();
    final pending=_bookings.where((b)=>b['status']=='pending').length;
    final confirmed=_bookings.where((b)=>b['status']=='confirmed').length;
    final live=_events.where((e)=>e['status']=='published').length;
    return Scaffold(
      appBar:AppBar(title:Text(t('Organizer workspace','بوابة المنظم')),actions:[
        IconButton(onPressed:_loading?null:_load,icon:const Icon(Icons.refresh)),
        IconButton(onPressed:()=>context.push('/profile'),icon:const Icon(Icons.settings_outlined)),
      ]),
      floatingActionButton:_tab==1?FloatingActionButton.extended(onPressed:_working?null:()=>_edit(),icon:const Icon(Icons.add),label:Text(t('New event','فعالية جديدة'))):null,
      body:_loading?const Center(child:CircularProgressIndicator()):_error!=null?Center(child:Column(mainAxisSize:MainAxisSize.min,children:[Text(_error!),TextButton(onPressed:_load,child:Text(t('Retry','إعادة المحاولة')))])):RefreshIndicator(onRefresh:_load,child:ListView(padding:const EdgeInsets.all(16),children:[
        if(_working)const LinearProgressIndicator(),
        if(_tab==0)...[
          Card(color:const Color(0xff4b3525),child:Padding(padding:const EdgeInsets.all(24),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
            Text(t('YOUR PARTNER WORKSPACE','مساحة الشركاء'),style:const TextStyle(color:Color(0xffe5bc82),fontWeight:FontWeight.bold)),
            const SizedBox(height:12),Text(t('Welcome, organizer','أهلاً بك، أيها المنظم'),style:const TextStyle(color:Colors.white,fontSize:25,fontWeight:FontWeight.bold)),
            const SizedBox(height:10),Text(t('Create meaningful journeys across Jordan.','أنشئ رحلات مميزة في الأردن.'),style:const TextStyle(color:Colors.white70)),
          ]))),
          const SizedBox(height:12),
          Wrap(spacing:8,runSpacing:8,children:[
            _metric(t('Total events','الفعاليات'),_events.length,Icons.event),
            _metric(t('Published','منشورة'),live,Icons.public),
            _metric(t('Pending requests','طلبات معلقة'),pending,Icons.pending_actions),
            _metric(t('Confirmed','مؤكدة'),confirmed,Icons.people_outline),
          ]),
          const SizedBox(height:16),
          FilledButton.icon(onPressed:_working?null:()=>_edit(),icon:const Icon(Icons.add),label:Text(t('Create trip or event','إنشاء رحلة أو فعالية'))),
          OutlinedButton.icon(onPressed:()=>setState(()=>_tab=4),icon:const Icon(Icons.storefront),label:Text(t('Marketplace workspace','إدارة السوق'))),
          OutlinedButton.icon(onPressed:()=>setState(()=>_tab=2),icon:const Icon(Icons.confirmation_number_outlined),label:Text(t('Manage booking requests','إدارة طلبات الحجز'))),
        ],
        if(_tab==1)...[
          Text(t('My trips & events','رحلاتي وفعالياتي'),style:Theme.of(context).textTheme.headlineSmall),
          if(_events.isEmpty)Padding(padding:const EdgeInsets.all(24),child:Text(t('Create your first event.','أنشئ فعاليتك الأولى.'))),
          for(final e in _events.where((e)=>e['kind']!='market'))Card(child:Padding(padding:const EdgeInsets.all(14),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
            Text(e['title'].toString(),style:Theme.of(context).textTheme.titleLarge),
            Text("${e['destination']} · ${e['kind']} · ${e['status']}"),
            Text("${_date(e['starts_at'])} · ${e['price_jod']} JOD"),
            Text("${_bookings.where((b)=>b['event_id']==e['id']&&b['status']=='confirmed').length}/${e['capacity']} ${t('confirmed','مؤكدة')}"),
            if(e['announcement'].toString().isNotEmpty)Text(e['announcement'].toString()),
            Wrap(spacing:8,children:[
              if(e['status']!='cancelled')TextButton(onPressed:_working?null:()=>_edit(e),child:Text(t('Edit / announce','تعديل / إعلان'))),
              if(e['status']=='draft')TextButton(onPressed:_working?null:()=>_status(e,'published'),child:Text(t('Publish','نشر'))),
              if(e['status']!='cancelled')TextButton(onPressed:_working?null:()=>_status(e,'cancelled'),child:Text(t('Cancel','إلغاء'))),
            ]),
          ]))),
          const SizedBox(height:90),
        ],
        if(_tab==2)...[
          Text(t('Booking requests','طلبات الحجز'),style:Theme.of(context).textTheme.headlineSmall),
          if(_bookings.isEmpty)Padding(padding:const EdgeInsets.all(24),child:Text(t('No requests yet.','لا توجد طلبات بعد.'))),
          for(final b in _bookings)Card(child:Padding(padding:const EdgeInsets.all(12),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
            Text(b['display_name'].toString(),style:Theme.of(context).textTheme.titleMedium),
            Text("${_title(b['event_id'])} · ${b['status']}"),
            if(b['status']=='pending')Wrap(spacing:8,children:[
              FilledButton(onPressed:_working?null:()=>_write(()async{await _db.from('organizer_bookings').update({'status':'confirmed'}).eq('id',b['id']).select().single();}),child:Text(t('Confirm','تأكيد'))),
              OutlinedButton(onPressed:_working?null:()=>_write(()async{await _db.from('organizer_bookings').update({'status':'rejected'}).eq('id',b['id']).select().single();}),child:Text(t('Reject','رفض'))),
            ]),
          ]))),
        ],
        if(_tab==4)...[
          Text(t('Marketplace workspace','إدارة السوق'),style:Theme.of(context).textTheme.headlineSmall),
          Card(child:ListTile(leading:const Icon(Icons.storefront),title:Text(t('Marketplace seller','بائع السوق')),subtitle:Text(t('Products, stock and customer orders','المنتجات والمخزون وطلبات العملاء')),trailing:const Icon(Icons.chevron_right),onTap:()=>Navigator.of(context).push(MaterialPageRoute(builder:(_)=>const MarketplaceWorkspace(manage:true))))),
          const SizedBox(height:12),
          Text(t('Marketplace organizer','منظم السوق'),style:Theme.of(context).textTheme.titleLarge),
          FilledButton.icon(onPressed:_working?null:()=>_edit(null,'market'),icon:const Icon(Icons.add),label:Text(t('Create marketplace event','إنشاء فعالية سوق'))),
          for(final e in _events.where((e)=>e['kind']=='market'))Card(child:Padding(padding:const EdgeInsets.all(12),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
            Text(e['title'].toString(),style:Theme.of(context).textTheme.titleLarge),
            Text("${e['destination']} · ${e['status']} · ${_date(e['starts_at'])}"),
            Text("${_bookings.where((b)=>b['event_id']==e['id']&&b['status']=='confirmed').length}/${e['capacity']} ${t('confirmed','مؤكدة')}"),
            Wrap(spacing:8,children:[
              if(e['status']!='cancelled')TextButton(onPressed:_working?null:()=>_edit(e),child:Text(t('Edit / announce','تعديل / إعلان'))),
              if(e['status']=='draft')TextButton(onPressed:_working?null:()=>_status(e,'published'),child:Text(t('Publish','نشر'))),
              if(e['status']!='cancelled')TextButton(onPressed:_working?null:()=>_status(e,'cancelled'),child:Text(t('Cancel','إلغاء'))),
              TextButton(onPressed:()=>setState(()=>_tab=2),child:Text(t('Bookings','الحجوزات'))),
            ]),
          ]))),
        ],
        if(_tab==3)...[
          ListTile(leading:const Icon(Icons.person),title:Text(t('Profile and settings','الملف والإعدادات')),onTap:()=>context.push('/profile')),
          ListTile(leading:const Icon(Icons.logout),title:Text(t('Sign out','تسجيل الخروج')),onTap:()async{await _db.auth.signOut();if(context.mounted)context.go('/login');}),
        ],
      ])),
      bottomNavigationBar:NavigationBar(selectedIndex:_tab,onDestinationSelected:(i)=>setState(()=>_tab=i),destinations:[
        NavigationDestination(icon:const Icon(Icons.dashboard_outlined),label:t('Home','الرئيسية')),
        NavigationDestination(icon:const Icon(Icons.event_outlined),label:t('Events','الفعاليات')),
        NavigationDestination(icon:const Icon(Icons.people_outline),label:t('Bookings','الحجوزات')),
        NavigationDestination(icon:const Icon(Icons.settings_outlined),label:t('Account','الحساب')),
        NavigationDestination(icon:const Icon(Icons.storefront),label:t('Market','السوق')),
      ]),
    );
  }
  Widget _metric(String label,int n,IconData icon)=>SizedBox(width:150,child:Card(child:Padding(padding:const EdgeInsets.all(14),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[Icon(icon),Text('$n',style:Theme.of(context).textTheme.headlineMedium),Text(label)]))));
}
class _EventEditor extends StatefulWidget{
  const _EventEditor({required this.event,required this.arabic,this.initialKind='trip'});
  final Map<String,dynamic>? event; final bool arabic; final String initialKind;
  @override State<_EventEditor> createState()=>_EventEditorState();
}
class _EventEditorState extends State<_EventEditor>{
  final _form=GlobalKey<FormState>();
  late final TextEditingController _title,_destination,_description,_price,_capacity,_announcement;
  late String _kind;late DateTime _date;
  String t(String en,String ar)=>widget.arabic?ar:en;
  @override void initState(){
    super.initState();final e=widget.event;
    _title=TextEditingController(text:e?['title']?.toString()??'');
    _destination=TextEditingController(text:e?['destination']?.toString()??'');
    _description=TextEditingController(text:e?['description']?.toString()??'');
    _price=TextEditingController(text:e?['price_jod']?.toString()??'0');
    _capacity=TextEditingController(text:e?['capacity']?.toString()??'20');
    _announcement=TextEditingController(text:e?['announcement']?.toString()??'');
    _kind=e?['kind']?.toString()??widget.initialKind;
    _date=DateTime.tryParse(e?['starts_at']?.toString()??'')?.toLocal()??DateTime.now().add(const Duration(days:1));
  }
  @override void dispose(){for(final c in [_title,_destination,_description,_price,_capacity,_announcement]){c.dispose();}super.dispose();}
  Future<void> _pick()async{
    final now=DateTime.now();
    final d=await showDatePicker(context:context,initialDate:_date.isBefore(now)?now:_date,firstDate:DateTime(now.year,now.month,now.day),lastDate:now.add(const Duration(days:3650)));
    if(d==null||!mounted)return;
    final time=await showTimePicker(context:context,initialTime:TimeOfDay.fromDateTime(_date));
    if(time==null||!mounted)return;
    setState(()=>_date=DateTime(d.year,d.month,d.day,time.hour,time.minute));
  }
  @override Widget build(BuildContext context)=>AlertDialog(
    title:Text(widget.event==null?t('New trip or event','رحلة أو فعالية جديدة'):t('Edit event','تعديل الفعالية')),
    content:Form(key:_form,child:SingleChildScrollView(child:Column(mainAxisSize:MainAxisSize.min,children:[
      _field(_title,t('Title','العنوان'),120,3),
      _field(_destination,t('Destination','الوجهة'),120,2),
      DropdownButtonFormField<String>(value:_kind,items:[DropdownMenuItem(value:'trip',child:Text(t('Trip','رحلة'))),DropdownMenuItem(value:'event',child:Text(t('Event','فعالية'))),DropdownMenuItem(value:'market',child:Text(t('Marketplace event','فعالية سوق')))],onChanged:(v)=>setState(()=>_kind=v??'trip')),
      _field(_description,t('Description','الوصف'),3000,0),
      TextFormField(controller:_price,keyboardType:const TextInputType.numberWithOptions(decimal:true),decoration:InputDecoration(labelText:t('Price (JOD)','السعر (د.أ)')),validator:(v){final n=double.tryParse(v??'');return n==null||!n.isFinite||n<0||n>99999999?t('Invalid price','سعر غير صالح'):null;}),
      TextFormField(controller:_capacity,keyboardType:TextInputType.number,decoration:InputDecoration(labelText:t('Capacity','السعة')),validator:(v){final n=int.tryParse(v??'');return n==null||n<1||n>500?t('Use 1–500','استخدم ١–٥٠٠'):null;}),
      _field(_announcement,t('Announcement','الإعلان'),1000,0),
      TextButton.icon(onPressed:_pick,icon:const Icon(Icons.calendar_month),label:Text(_date.toString().substring(0,16))),
    ]))),
    actions:[TextButton(onPressed:()=>Navigator.pop(context),child:Text(t('Back','رجوع'))),FilledButton(onPressed:(){if(_form.currentState!.validate()){Navigator.pop(context,{'title':_title.text.trim(),'destination':_destination.text.trim(),'description':_description.text.trim(),'kind':_kind,'starts_at':_date.toUtc().toIso8601String(),'price_jod':double.parse(_price.text),'capacity':int.parse(_capacity.text),'announcement':_announcement.text.trim()});}},child:Text(t('Save','حفظ')))],
  );
  Widget _field(TextEditingController c,String label,int max,int min)=>TextFormField(controller:c,maxLength:max,maxLines:max>120?3:1,decoration:InputDecoration(labelText:label),validator:(v)=>(v??'').trim().length<min?t('Required','مطلوب'):null);
}
