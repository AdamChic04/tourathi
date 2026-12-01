import 'dart:async';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/providers/app_provider.dart';

const _destinations = <String,String>{
  'Petra':'assets/images/places/maan-petra.webp',
  'Wadi Rum':'assets/images/places/maan-wadi-rum.webp',
  'Jerash':'assets/images/places/jerash-roman-city.webp',
  'Dead Sea':'assets/images/home/dead_sea.jpg',
};
const _groups = <String,String>{
  'petra-night-photographers':'Petra Night Photographers',
  'wadi-rum-hikers':'Wadi Rum Hikers',
  'north-jordan-nature':'North Jordan Nature',
};
class CommunityPortal extends StatefulWidget {
  const CommunityPortal({super.key});
  @override
  State<CommunityPortal> createState()=>_CommunityPortalState();
}
class _CommunityPortalState extends State<CommunityPortal> {
  final _client=Supabase.instance.client;
  late Future<List<Map<String,dynamic>>> _stories;
  String t(String en,String ar)=>context.read<AppProvider>().isArabic?ar:en;
  @override
  void initState(){super.initState(); _stories=_fetch();}
  Future<List<Map<String,dynamic>>> _fetch() async => await _client.from('portal_stories').select().gt('created_at',DateTime.now().toUtc().subtract(const Duration(hours:24)).toIso8601String()).order('created_at',ascending:false).limit(60);
  Future<void> _refresh() async { final f=_fetch(); setState(()=>_stories=f); try{await f;}catch(_){} }
  Future<void> _create() async {
    final input=TextEditingController(); String destination='Petra';
    final result=await showDialog<Map<String,String>>(context:context,builder:(ctx)=>StatefulBuilder(builder:(ctx,update)=>AlertDialog(title:Text(t('Share a 24-hour story','شارك قصة لمدة ٢٤ ساعة')),content:Column(mainAxisSize:MainAxisSize.min,children:[
      DropdownButtonFormField<String>(value:destination,items:_destinations.keys.map((v)=>DropdownMenuItem(value:v,child:Text(v))).toList(),onChanged:(v){if(v!=null)update(()=>destination=v);}),
      TextField(controller:input,maxLength:300,maxLines:3,decoration:InputDecoration(hintText:t('What did you discover?','ماذا اكتشفت؟'))),
    ]),actions:[TextButton(onPressed:()=>Navigator.pop(ctx),child:Text(t('Cancel','إلغاء'))),FilledButton(onPressed:(){if(input.text.trim().isNotEmpty)Navigator.pop(ctx,{'body':input.text.trim(),'destination':destination});},child:Text(t('Share','مشاركة')))])));
    input.dispose();
    if(result==null||!mounted)return;
    try{await _client.from('portal_stories').insert(result);if(mounted)await _refresh();}catch(_){if(mounted)ScaffoldMessenger.of(context).showSnackBar(SnackBar(content:Text(t('Story was not posted. Check connection and setup.','لم يتم نشر القصة. تحقق من الاتصال.'))));}
  }
  void _view(Map<String,dynamic> story){
    showDialog<void>(context:context,builder:(ctx)=>AlertDialog(contentPadding:EdgeInsets.zero,clipBehavior:Clip.antiAlias,content:Column(mainAxisSize:MainAxisSize.min,children:[
      Image.asset(_destinations[story['destination']]??_destinations.values.first,height:240,width:double.infinity,fit:BoxFit.cover,errorBuilder:(_,__,___)=>const SizedBox(height:100,child:Icon(Icons.landscape))),
      Padding(padding:const EdgeInsets.all(20),child:Text(story['body'].toString(),style:Theme.of(ctx).textTheme.titleLarge)),
      Text(story['destination'].toString()),
    ]),actions:[if(story['user_id']==_client.auth.currentUser?.id) TextButton(onPressed:()async{Navigator.pop(ctx);try{await _client.from('portal_stories').delete().eq('id',story['id']);if(mounted)await _refresh();}catch(_){if(mounted)ScaffoldMessenger.of(context).showSnackBar(SnackBar(content:Text(t('Delete failed','تعذر الحذف'))));}},child:Text(t('Delete','حذف'))),TextButton(onPressed:()=>Navigator.pop(ctx),child:Text(t('Close','إغلاق')))]));
  }
  @override
  Widget build(BuildContext context){
    context.watch<AppProvider>();
    return Scaffold(appBar:AppBar(title:Text(t('Community','المجتمع')),actions:[IconButton(tooltip:t('Chats','المحادثات'),onPressed:()=>context.push('/portal-chats'),icon:const Icon(Icons.forum_outlined))]),body:RefreshIndicator(onRefresh:_refresh,child:ListView(physics:const AlwaysScrollableScrollPhysics(),padding:const EdgeInsets.all(18),children:[
      Text(t('Jordan through your eyes','الأردن بعيونكم'),style:Theme.of(context).textTheme.headlineSmall),
      Text(t('Share your memories and connect with fellow travelers.','شارك ذكرياتك وتواصل مع المسافرين.')),
      const SizedBox(height:20),
      Row(children:[Expanded(child:Text(t('Stories · 24 hours','القصص · ٢٤ ساعة'),style:Theme.of(context).textTheme.titleMedium)),TextButton.icon(onPressed:_create,icon:const Icon(Icons.add),label:Text(t('Add story','إضافة قصة')))]),
      FutureBuilder<List<Map<String,dynamic>>>(future:_stories,builder:(context,snapshot){
        if(snapshot.hasError)return ListTile(title:Text(t('Stories unavailable','القصص غير متاحة')),subtitle:Text(t('Check the connection and database setup.','تحقق من الاتصال وإعداد قاعدة البيانات.')),trailing:IconButton(onPressed:_refresh,icon:const Icon(Icons.refresh)));
        if(!snapshot.hasData)return const LinearProgressIndicator();
        final rows=snapshot.data!;
        if(rows.isEmpty)return Padding(padding:const EdgeInsets.all(18),child:Text(t('Be the first to share a story.','كن أول من يشارك قصة.')));
        return SizedBox(height:160,child:ListView.separated(scrollDirection:Axis.horizontal,itemCount:rows.length,separatorBuilder:(_,__)=>const SizedBox(width:10),itemBuilder:(context,i){final s=rows[i];return SizedBox(width:105,child:Card(clipBehavior:Clip.antiAlias,child:InkWell(onTap:()=>_view(s),child:Stack(fit:StackFit.expand,children:[
          Image.asset(_destinations[s['destination']]??_destinations.values.first,fit:BoxFit.cover,errorBuilder:(_,__,___)=>const ColoredBox(color:Colors.black26)),
          const DecoratedBox(decoration:BoxDecoration(gradient:LinearGradient(begin:Alignment.topCenter,end:Alignment.bottomCenter,colors:[Colors.transparent,Colors.black87]))),
          Positioned(bottom:10,left:8,right:8,child:Text(s['body'].toString(),maxLines:3,overflow:TextOverflow.ellipsis,style:const TextStyle(color:Colors.white,fontWeight:FontWeight.bold))),
        ]))));}));
      }),
      const SizedBox(height:20),
      Card(child:ListTile(leading:const Icon(Icons.photo_library_outlined),title:Text(t('Travel feed & journal','منشورات ومذكرات السفر')),subtitle:Text(t('Share photos, read posts, like and comment.','شارك الصور واقرأ المنشورات وتفاعل معها.')),trailing:const Icon(Icons.chevron_right),onTap:()=>context.push('/social-journal'))),
      Card(child:ListTile(leading:const Icon(Icons.groups_outlined),title:Text(t('Travel group chats','محادثات مجموعات السفر')),subtitle:Text(t('Join a community and exchange messages.','انضم إلى مجتمع وتبادل الرسائل.')),trailing:const Icon(Icons.chevron_right),onTap:()=>context.push('/portal-chats'))),
    ])));
  }
}
class PortalChats extends StatelessWidget {
  const PortalChats({super.key});
  @override
  Widget build(BuildContext context){
    final ar=context.watch<AppProvider>().isArabic;
    return Scaffold(appBar:AppBar(title:Text(ar?'المحادثات':'Travel chats')),body:ListView(padding:const EdgeInsets.all(16),children:[
      for(final g in _groups.entries) Card(child:ListTile(leading:const CircleAvatar(child:Icon(Icons.groups)),title:Text(g.value),trailing:const Icon(Icons.chevron_right),onTap:()=>context.push('/portal-chats/${g.key}'))),
    ]));
  }
}
class PortalGroupChat extends StatefulWidget {
  const PortalGroupChat({super.key,required this.groupId});
  final String groupId;
  @override
  State<PortalGroupChat> createState()=>_PortalGroupChatState();
}
class _PortalGroupChatState extends State<PortalGroupChat>{
  final _client=Supabase.instance.client;
  final _input=TextEditingController();
  List<Map<String,dynamic>> _messages=[];
  bool _joined=false,_loading=true,_sending=false,_failed=false,_refreshing=false;
  Timer? _timer;
  String t(String en,String ar)=>context.read<AppProvider>().isArabic?ar:en;
  @override
  void initState(){super.initState();_load();_timer=Timer.periodic(const Duration(seconds:5),(_)=>_load());}
  @override
  void dispose(){_timer?.cancel();_input.dispose();super.dispose();}
  Future<void> _load() async{
    if(_refreshing||_sending)return;_refreshing=true;
    try{
      final member=await _client.from('portal_group_members').select('group_id').eq('group_id',widget.groupId).maybeSingle();
      final messages=member==null?<Map<String,dynamic>>[]:await _client.from('portal_group_messages').select().eq('group_id',widget.groupId).order('created_at',ascending:false).limit(100);
      if(mounted)setState((){_joined=member!=null;_messages=messages;_loading=false;_failed=false;});
    }catch(_){if(mounted)setState((){_loading=false;_failed=true;});}finally{_refreshing=false;}
  }
  Future<void> _join() async{
    if(_sending)return;setState(()=>_sending=true);
    try{if(_joined){await _client.from('portal_group_members').delete().eq('group_id',widget.groupId).eq('user_id',_client.auth.currentUser!.id);}else{await _client.from('portal_group_members').insert({'group_id':widget.groupId});}}
    catch(_){if(mounted)_notice();}finally{if(mounted){setState(()=>_sending=false);await _load();}}
  }
  void _notice()=>ScaffoldMessenger.of(context).showSnackBar(SnackBar(content:Text(t('Action failed. Please retry.','تعذر تنفيذ العملية. حاول مجدداً.'))));
  Future<void> _send() async{
    final body=_input.text.trim();if(body.isEmpty||_sending||!_joined)return;
    setState(()=>_sending=true);
    try{await _client.from('portal_group_messages').insert({'group_id':widget.groupId,'body':body});if(mounted)_input.clear();}catch(_){if(mounted)_notice();}finally{if(mounted){setState(()=>_sending=false);await _load();}}
  }
  @override
  Widget build(BuildContext context){
    context.watch<AppProvider>();
    final uid=_client.auth.currentUser?.id;
    return Scaffold(appBar:AppBar(title:Text(_groups[widget.groupId]??t('Group chat','محادثة المجموعة')),actions:[if(_joined)TextButton(onPressed:_sending?null:_join,child:Text(t('Leave','مغادرة')))]),body:_loading?const Center(child:CircularProgressIndicator()):_failed?Center(child:TextButton.icon(onPressed:_load,icon:const Icon(Icons.refresh),label:Text(t('Chat unavailable · Retry','المحادثة غير متاحة · أعد المحاولة')))) : !_joined?Center(child:FilledButton.icon(onPressed:_sending?null:_join,icon:const Icon(Icons.group_add),label:Text(t('Join this group','انضم للمجموعة')))):Column(children:[
      Expanded(child:_messages.isEmpty?Center(child:Text(t('Start the conversation.','ابدأ المحادثة.'))):ListView.builder(reverse:true,padding:const EdgeInsets.all(12),itemCount:_messages.length,itemBuilder:(context,i){final m=_messages[i];final mine=m['user_id']==uid;return Align(alignment:mine?AlignmentDirectional.centerEnd:AlignmentDirectional.centerStart,child:Card(color:mine?Theme.of(context).colorScheme.primaryContainer:null,child:Padding(padding:const EdgeInsets.all(12),child:Column(crossAxisAlignment:CrossAxisAlignment.start,mainAxisSize:MainAxisSize.min,children:[Text(mine?t('You','أنت'):t('Traveler','مسافر'),style:Theme.of(context).textTheme.labelSmall),Text(m['body'].toString())]))));})),
      SafeArea(top:false,child:Padding(padding:const EdgeInsets.all(12),child:Row(children:[Expanded(child:TextField(controller:_input,maxLength:2000,decoration:InputDecoration(hintText:t('Write a message','اكتب رسالة'),counterText:''),onSubmitted:(_)=>_send())),IconButton(onPressed:_sending?null:_send,icon:const Icon(Icons.send))]))),
    ]));
  }
}
