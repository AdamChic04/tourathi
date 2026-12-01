import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../shell/main_shell.dart';

class RolePortal extends StatefulWidget {
  const RolePortal({super.key});
  @override
  State<RolePortal> createState() => _RolePortalState();
}
class _RolePortalState extends State<RolePortal> {
  late Future<String> _role;
  @override
  void initState(){super.initState();_role=_load();}
  Future<String> _load() async {
    final client=Supabase.instance.client;
    final user=client.auth.currentUser;
    if(user==null)throw StateError('Sign in required');
    final row=await client.from('account_roles').select('role').eq('user_id',user.id).single();
    final role=row['role'] as String;
    if(!['tourist','organizer','seller','admin'].contains(role))throw StateError('Unknown role');
    return role;
  }
  @override
  Widget build(BuildContext context)=>FutureBuilder<String>(future:_role,builder:(context,snapshot){
    if(snapshot.hasError)return Scaffold(body:Center(child:Column(mainAxisSize:MainAxisSize.min,children:[
      const Text('Your account access could not be verified.'),
      FilledButton(onPressed:()=>setState(()=>_role=_load()),child:const Text('Retry')),
      TextButton(onPressed:()async{await Supabase.instance.client.auth.signOut();if(context.mounted)context.go('/login');},child:const Text('Sign out')),
    ])));
    if(!snapshot.hasData)return const Scaffold(body:Center(child:CircularProgressIndicator()));
    final role=snapshot.data!;
    if(role=='tourist')return const MainShell();
    final title=switch(role){'organizer'=>'Organizer portal','seller'=>'Marketplace seller portal',_=>'Administration portal'};
    final features=switch(role){
      'organizer'=>['Trip management','Event management','Participants and bookings','Announcements'],
      'seller'=>['Product catalog','Inventory','Orders','Sales'],
      _=>['User management','Role approvals','Destination management','Community moderation'],
    };
    return Scaffold(appBar:AppBar(title:Text(title),actions:[IconButton(tooltip:'Account settings',onPressed:()=>context.push('/profile'),icon:const Icon(Icons.settings_outlined))]),body:ListView(padding:const EdgeInsets.all(20),children:[
      Text(title,style:Theme.of(context).textTheme.headlineMedium),
      const SizedBox(height:12),
      const Text('Your role has been verified. Management tools are not yet connected.'),
      const SizedBox(height:16),
      for(final feature in features)Card(child:ListTile(leading:const Icon(Icons.lock_clock_outlined),title:Text(feature),subtitle:const Text('Not implemented yet'))),
      const SizedBox(height:20),
      OutlinedButton.icon(onPressed:()async{await Supabase.instance.client.auth.signOut();if(context.mounted)context.go('/login');},icon:const Icon(Icons.logout),label:const Text('Sign out')),
    ]));
  });
}
