import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../../core/providers/app_provider.dart';
import '../../core/widgets/heritage_design.dart';
import '../food/taste_jordan_screen.dart';

class AdminPortal extends StatefulWidget {
  const AdminPortal({super.key});
  @override State<AdminPortal> createState()=>_AdminPortalState();
}
class _AdminPortalState extends State<AdminPortal>{
  final db=Supabase.instance.client;
  List<Map<String,dynamic>> roles=[],profiles=[],places=[],reports=[],audit=[];
  bool loading=true,busy=false; String? error; int tab=0;
  String t(String en,String ar)=>context.read<AppProvider>().isArabic?ar:en;
  @override void initState(){super.initState();load();}
  Future<void> load()async{
    if(mounted)setState((){loading=true;error=null;});
    try{
      final uid=db.auth.currentUser!.id;
      final role=await db.from('account_roles').select('role').eq('user_id',uid).single();
      if(role['role']!='admin')throw StateError('Admin access required');
      final r=await db.from('account_roles').select().order('created_at');
      final p=await db.from('profiles').select('id,full_name');
      final d=await db.from('places').select('id,name_en,name_ar,is_published,description_en,description_ar').order('name_en');
      final c=await db.from('content_reports').select().order('created_at',ascending:false);
      final a=await db.from('portal_role_audit').select().order('created_at',ascending:false).limit(100);
      if(mounted)setState((){roles=r;profiles=p;places=d;reports=c;audit=a;});
    }catch(_){if(mounted)setState(()=>error=t('Could not load administrative workspace.','تعذر تحميل لوحة الإدارة.'));}
    finally{if(mounted)setState(()=>loading=false);}
  }
  Future<void> write(Future<void> Function() action)async{
    if(busy)return;
    setState(()=>busy=true);
    try{await action();await load();}
    catch(e){if(mounted)ScaffoldMessenger.of(context).showSnackBar(SnackBar(content:Text(e is PostgrestException?e.message:t('Update failed','تعذر التحديث'))));}
    finally{if(mounted)setState(()=>busy=false);}
  }
  Future<void> changeRole(Map<String,dynamic> user,String role)async{
    final confirmed=await showDialog<bool>(context:context,builder:(c)=>AlertDialog(title:Text(t('Change account access?','تغيير صلاحيات الحساب؟')),content:Text('${name(user['user_id'])}: ${user['role']} → $role'),actions:[TextButton(onPressed:()=>Navigator.pop(c,false),child:Text(t('Cancel','إلغاء'))),FilledButton(onPressed:()=>Navigator.pop(c,true),child:Text(t('Confirm','تأكيد')))]));
    if(confirmed==true&&mounted)await write(()async{await db.from('account_roles').update({'role':role}).eq('user_id',user['user_id']).select().single();});
  }
  String name(dynamic id)=>profiles.where((p)=>p['id']==id).map((p)=>p['full_name']?.toString()??'').firstOrNull??id.toString();
  @override Widget build(BuildContext context){
    final ar=context.watch<AppProvider>().isArabic;
    return Scaffold(appBar:AppBar(title:Text(t('TouRathi administration','إدارة تراثي')),actions:[IconButton(onPressed:loading?null:load,icon:const Icon(Icons.refresh)),IconButton(onPressed:()=>context.push('/profile'),icon:const Icon(Icons.settings_outlined))]),body:loading?const Center(child:CircularProgressIndicator()):error!=null?Center(child:TextButton(onPressed:load,child:Text(error!))):RefreshIndicator(onRefresh:load,child:ListView(padding:const EdgeInsets.all(16),children:[
      if(busy)const LinearProgressIndicator(),
      if(tab==0)...[
        HeritagePhotoCard(photo:Heritage.petra,title:t('Protect Jordan’s digital heritage','احمِ التراث الرقمي للأردن'),subtitle:t('Manage accounts, destinations and community reports.','إدارة الحسابات والوجهات والبلاغات.'),height:245,arabic:ar,onTap:()=>setState(()=>tab=1)),
        const SizedBox(height:16),
        for(final m in [(t('Accounts','الحسابات'),roles.length),(t('Organizers','المنظمون'),roles.where((r)=>r['role']=='organizer').length),(t('Published destinations','الوجهات المنشورة'),places.where((p)=>p['is_published']==true).length),(t('Open reports','البلاغات المفتوحة'),reports.where((r)=>r['status']=='open').length)])Card(child:ListTile(title:Text(m.$1),trailing:Text('${m.$2}',style:Theme.of(context).textTheme.headlineSmall))),
        Card(child:ListTile(leading:const Icon(Icons.restaurant_menu),title:Text(t('Food host approvals','مراجعة مضيفي الطعام')),subtitle:Text(t('Approve local meals and remove listings','وافق على الوجبات المحلية أو أزل العروض')),trailing:const Icon(Icons.chevron_right),onTap:()=>Navigator.of(context).push(MaterialPageRoute(builder:(_)=>const FoodReviewWorkspace())))),
        TextButton(onPressed:()async{await db.auth.signOut();if(context.mounted)context.go('/login');},child:Text(t('Sign out','تسجيل الخروج'))),
      ],
      if(tab==1)...[
        Text(t('Account permissions','صلاحيات الحسابات'),style:Theme.of(context).textTheme.headlineSmall),
        for(final r in roles)Card(child:ListTile(title:Text(name(r['user_id'])),subtitle:Text('${r['role']} · ${r['user_id']}'),trailing:r['role']=='admin'?const Icon(Icons.lock_outline):PopupMenuButton<String>(enabled:!busy,onSelected:(role)=>changeRole(r,role),itemBuilder:(_)=>[for(final role in ['tourist','organizer','seller'])PopupMenuItem(value:role,child:Text(role))]))),
        const SizedBox(height:12),Text(t('Recent role changes','تغييرات الصلاحيات الأخيرة'),style:Theme.of(context).textTheme.titleLarge),
        for(final a in audit)ListTile(title:Text('${name(a['target_id'])} · ${a['old_role']} → ${a['new_role']}'),subtitle:Text(a['created_at'].toString())),
      ],
      if(tab==2)...[
        Text(t('Destination publication','نشر الوجهات'),style:Theme.of(context).textTheme.headlineSmall),
        for(final p in places)Card(child:SwitchListTile(title:Text((ar?p['name_ar']:p['name_en']).toString()),subtitle:Text(p['id'].toString()),value:p['is_published']==true,onChanged:busy?null:(v)=>write(()async{await db.from('places').update({'is_published':v}).eq('id',p['id']).select().single();}))),
      ],
      if(tab==3)...[
        Text(t('Community report queue','بلاغات المجتمع'),style:Theme.of(context).textTheme.headlineSmall),
        if(reports.isEmpty)Text(t('No reports yet.','لا توجد بلاغات.')),
        for(final r in reports)Card(child:ListTile(title:Text('${r['content_type']} · ${r['reason']}'),subtitle:Text('${r['details']??''}\n${r['content_id']} · ${r['status']}'),trailing:PopupMenuButton<String>(enabled:!busy,onSelected:(v)=>write(()async{await db.from('content_reports').update({'status':v}).eq('id',r['id']).select().single();}),itemBuilder:(_)=>[for(final s in ['reviewing','resolved','dismissed'])PopupMenuItem(value:s,child:Text(s))]))),
      ],
    ])),bottomNavigationBar:HeritageNav(index:tab,onSelect:(i)=>setState(()=>tab=i),items:[(Icons.dashboard_outlined,t('Home','الرئيسية')),(Icons.manage_accounts_outlined,t('Accounts','الحسابات')),(Icons.place_outlined,t('Places','الوجهات')),(Icons.flag_outlined,t('Reports','البلاغات'))]));
  }
}
