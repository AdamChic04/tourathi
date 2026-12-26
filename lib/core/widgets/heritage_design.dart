import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// Shared visual system for the tourist and organizer landing screens.
class Heritage {
  Heritage._();
  static const forest=Color(0xFF112F29);
  static const deep=Color(0xFF0C211D);
  static const panel=Color(0xFF213D33);
  static const gold=Color(0xFFE8C58A);
  static const cream=Color(0xFFFFF4DE);
  static const muted=Color(0xFFD0D8CB);
  static const petra='assets/images/places/maan-petra.webp';
  static const rum='assets/images/places/maan-wadi-rum.webp';
  static const jerash='assets/images/places/jerash-roman-city.webp';
  static const dana='assets/images/places/tafilah-dana.webp';
  static TextStyle heading(bool ar,double size)=>ar?TextStyle(fontSize:size,fontWeight:FontWeight.w700,color:cream,height:1.16):GoogleFonts.playfairDisplay(fontSize:size,fontWeight:FontWeight.w600,color:cream,height:1.15);
  static const body=TextStyle(color:muted,fontSize:13,height:1.4);
  static const label=TextStyle(color:gold,fontSize:11,fontWeight:FontWeight.w700,letterSpacing:1.1);
  static BoxDecoration panelDecoration({double radius=22})=>BoxDecoration(
    gradient:const LinearGradient(begin:Alignment.topLeft,end:Alignment.bottomRight,colors:[Color(0xFF30483B),Color(0xFF152B25)]),
    borderRadius:BorderRadius.circular(radius),border:Border.all(color:gold.withValues(alpha:.30)),
    boxShadow:const [BoxShadow(color:Color(0x33000000),blurRadius:14,offset:Offset(0,5))]);
  static ButtonStyle get goldButton=>FilledButton.styleFrom(backgroundColor:gold,foregroundColor:deep,shape:RoundedRectangleBorder(borderRadius:BorderRadius.circular(24)),padding:const EdgeInsets.symmetric(horizontal:18,vertical:13));
}
class HeritageBackdrop extends StatelessWidget {
  const HeritageBackdrop({super.key,required this.child});
  final Widget child;
  @override Widget build(BuildContext context)=>DecoratedBox(
    decoration:const BoxDecoration(gradient:LinearGradient(begin:Alignment.topLeft,end:Alignment.bottomRight,colors:[Heritage.forest,Heritage.deep,Color(0xFF3A3224)])),
    child:child,
  );
}
class HeritagePhotoCard extends StatelessWidget {
  const HeritagePhotoCard({super.key,required this.photo,required this.title,required this.onTap,required this.arabic,this.subtitle='',this.eyebrow='',this.icon=Icons.arrow_forward_rounded,this.height=150,this.cta});
  final String photo,title,subtitle,eyebrow;
  final VoidCallback onTap;
  final bool arabic;
  final IconData icon;
  final double height;
  final String? cta;
  @override Widget build(BuildContext context)=>Semantics(button:true,label:title,child:Container(
    height:height,decoration:Heritage.panelDecoration(radius:24),
    child:ClipRRect(borderRadius:BorderRadius.circular(23),child:Material(color:Heritage.panel,child:InkWell(onTap:onTap,child:Stack(fit:StackFit.expand,children:[
      Image.asset(photo,fit:BoxFit.cover,errorBuilder:(_,__,___)=>const ColoredBox(color:Heritage.panel)),
      const DecoratedBox(decoration:BoxDecoration(gradient:LinearGradient(begin:Alignment.topCenter,end:Alignment.bottomCenter,colors:[Color(0x25000000),Color(0x300B201B),Color(0xF0091D18)],stops:[0,.25,1]))),
      Padding(padding:const EdgeInsets.all(15),child:Column(crossAxisAlignment:CrossAxisAlignment.start,mainAxisAlignment:MainAxisAlignment.end,children:[
        if(eyebrow.isNotEmpty)Container(padding:const EdgeInsets.symmetric(horizontal:10,vertical:4),decoration:BoxDecoration(color:Heritage.deep.withValues(alpha:.78),borderRadius:BorderRadius.circular(12)),child:Text(eyebrow,style:Heritage.label,maxLines:1,overflow:TextOverflow.ellipsis)),
        const Spacer(),
        Text(title,style:Heritage.heading(arabic,height>=230?32:19),maxLines:height>=230?3:2,overflow:TextOverflow.ellipsis),
        if(subtitle.isNotEmpty)...[const SizedBox(height:5),Text(subtitle,style:Heritage.body,maxLines:2,overflow:TextOverflow.ellipsis)],
        const SizedBox(height:9),
        Row(children:[
          if(cta!=null)Expanded(child:Align(alignment:AlignmentDirectional.centerStart,child:Container(padding:const EdgeInsets.symmetric(horizontal:13,vertical:7),decoration:BoxDecoration(color:Heritage.gold,borderRadius:BorderRadius.circular(20)),child:Text(cta!,style:const TextStyle(color:Heritage.deep,fontWeight:FontWeight.w700,fontSize:12),maxLines:1,overflow:TextOverflow.ellipsis))))else const Spacer(),
          const SizedBox(width:8),Icon(icon,color:Heritage.gold,size:22),
        ]),
      ])),
    ])))),
  ));
}
class HeritageNav extends StatelessWidget {
  const HeritageNav({super.key,required this.index,required this.onSelect,required this.items});
  final int index;
  final ValueChanged<int> onSelect;
  final List<(IconData,String)> items;
  @override Widget build(BuildContext context)=>ColoredBox(color:Heritage.deep,child:SafeArea(top:false,child:Padding(padding:const EdgeInsets.fromLTRB(10,8,10,6),child:Container(
    padding:const EdgeInsets.all(5),decoration:Heritage.panelDecoration(radius:25),
    child:Row(children:[for(var i=0;i<items.length;i++)Expanded(child:Semantics(selected:i==index,button:true,child:Material(color:Colors.transparent,child:InkWell(borderRadius:BorderRadius.circular(19),onTap:()=>onSelect(i),child:AnimatedContainer(duration:const Duration(milliseconds:200),padding:const EdgeInsets.symmetric(vertical:9,horizontal:2),decoration:BoxDecoration(color:i==index?Heritage.gold:Colors.transparent,borderRadius:BorderRadius.circular(18)),child:Column(mainAxisSize:MainAxisSize.min,children:[Icon(items[i].$1,size:23,color:i==index?Heritage.deep:Heritage.gold),const SizedBox(height:4),Text(items[i].$2,maxLines:1,overflow:TextOverflow.ellipsis,style:TextStyle(fontSize:10,fontWeight:FontWeight.w600,color:i==index?Heritage.deep:Heritage.cream))]))))))]),
  ))));
}
