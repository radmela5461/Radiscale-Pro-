package com.radiscale.app;
import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.view.View;
import android.widget.*;
import android.content.res.ColorStateList;
import android.text.TextUtils;

public final class DashboardStyle {
 final Context c;final boolean light;final int bg,card,edge,accent,fg,muted;
 DashboardStyle(Context c,String theme,boolean light){this.c=c;this.light=light;bg=light?0xffedf5f8:theme.equals("amoled")?0xff000000:0xff070e15;card=light?0xffffffff:0xff101b24;edge=light?0xffd0e0e8:0xff254353;accent=light?0xff007d92:0xff22deef;fg=light?0xff0e2330:0xffecf8fc;muted=light?0xff4e6675:0xff9cb6c6;}
 int dp(float n){return Math.round(n*c.getResources().getDisplayMetrics().density);}
 GradientDrawable bg(int fill,int stroke,int radius){GradientDrawable d=new GradientDrawable();d.setColor(fill);d.setCornerRadius(dp(radius));if(stroke!=0)d.setStroke(dp(1),stroke);return d;}
 void card(LinearLayout l){l.setBackground(bg(card,edge,18));l.setPadding(dp(14),dp(12),dp(14),dp(12));}
 void button(Button b,boolean primary){b.setAllCaps(false);b.setTextColor(primary?(light?0xffffffff:0xff00181c):fg);b.setTextSize(14);b.setMinHeight(dp(48));b.setMinimumHeight(dp(48));b.setPadding(dp(8),dp(9),dp(8),dp(9));b.setBackground(bg(primary?accent:card,primary?accent:edge,12));LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.topMargin=dp(6);lp.bottomMargin=dp(6);b.setLayoutParams(lp);}
 void chip(Button b,boolean selected){b.setBackgroundTintList(null);b.setTextColor(selected?(light?0xffffffff:0xff00181c):fg);b.setAllCaps(false);b.setTextSize(12);b.setMinWidth(0);b.setMinimumWidth(0);b.setMinHeight(dp(42));b.setMinimumHeight(dp(42));b.setPadding(dp(2),dp(6),dp(2),dp(6));b.setBackground(new android.graphics.drawable.RippleDrawable(ColorStateList.valueOf(0x4400CDE8),bg(selected?accent:card,selected?accent:edge,10),null));}
 void tint(CompoundButton b){b.setTextColor(fg);b.setButtonTintList(ColorStateList.valueOf(accent));}
 static final class Ring extends View{
  final Paint p=new Paint(3);final DashboardStyle style;String value="—",label="";float fraction=0;
  Ring(DashboardStyle s){super(s.c);style=s;setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_YES);}
  void set(String v,String l,float f){value=v;label=l;fraction=Math.max(0,Math.min(1,f));setContentDescription(l+" "+v);invalidate();}
  @Override protected void onDraw(Canvas c){super.onDraw(c);float w=getWidth(),h=getHeight(),r=Math.min(w*.39f,h*.32f),cx=w/2,cy=h*.40f; p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(style.dp(5));p.setStrokeCap(Paint.Cap.ROUND);p.setColor(style.edge);c.drawCircle(cx,cy,r,p);p.setColor(style.accent);c.drawArc(cx-r,cy-r,cx+r,cy+r,-90,360*fraction,false,p);p.setStyle(Paint.Style.FILL);p.setTextAlign(Paint.Align.CENTER);p.setTypeface(Typeface.create("sans-serif",Typeface.BOLD));p.setColor(style.fg);p.setTextSize(Math.min(style.dp(21),w*.22f));c.drawText(value,cx,cy-(p.ascent()+p.descent())/2,p);p.setTypeface(Typeface.create("sans-serif",Typeface.NORMAL));p.setColor(style.muted);p.setTextSize(Math.min(style.dp(11),w*.105f));c.drawText(label,cx,Math.min(h-style.dp(4),cy+r+style.dp(18)),p);}
 }
}
